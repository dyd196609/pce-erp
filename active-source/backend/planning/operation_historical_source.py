"""Read archived MES non-measurement proof without granting a current action."""
from copy import deepcopy
from decimal import Decimal

from masterdata.models import MasterDataWriteRequest
from system.models import OrganizationOperatingAuditRecord
from pde import operation_input_preparation_service as preparation
from pde.conditional_execution_preparation import (
    _quantity_reference_operation, is_quantity_basis, quantity_policy_readback,
)
from pde.models import StandardCapacity
from pde.operation_requirement_service import _proof_record_hash
from .mes_formal_source_admission import fail
from .operation_exemption_authority import VERSION_KEYS
from .operation_execution_mode import NON_QUANTIFIED_REQUIRED, task_execution_mode
from .operation_resource_selection_service import (
    precise_receipt_history, selection_authority, validate_precise_receipt,
)
from .scheduling_primitives import _hash

def _require(valid, message):
    if not valid:
        fail('MES_HISTORICAL_SOURCE_UNPROVEN', message)

def _audited_operation_anchor(operation, capacity, expected_hash, prepared_at):
    """Require an exact concrete Process snapshot from its original native write."""
    action = 'production.master_data.resource.maintain'
    audits = OrganizationOperatingAuditRecord.objects.filter(
        organization_id=operation.company_id, target_id=operation.pk,
        target_type='Process', action_code=action, created_at__lte=prepared_at,
    ).order_by('-created_at', '-pk')
    fields = {field.attname for field in operation._meta.concrete_fields
        if field.name != 'workload_source_selection'}
    for audit in audits:
        after = audit.after_snapshot
        state = after.get('state') or {}
        if (not fields.issubset(state) or _hash({key: state[key] for key in fields}) != expected_hash
                or state.get('work_center_id') != capacity.work_center_id
                or state.get('calculation_uom_id') != capacity.uom_id):
            continue
        authority = after.get('authorization') or {}
        imports = after.get('importContext') or {}
        if (after.get('factSource') != 'server' or authority.get('allowed') is not True
                or authority.get('actionCode') != action
                or str(authority.get('organizationId')) != str(operation.company_id)):
            continue
        ledger = MasterDataWriteRequest.objects.filter(
            pk=imports.get('actionRequestId'), organization_id=operation.company_id,
            source_identity_id=imports.get('sourceIdentityId'), action_code=action,
            entity_type='operations', status='COMMITTED', target_entity_id=str(operation.pk),
        ).first()
        if (ledger and ledger.result.get('auditId') == audit.pk
                and all(ledger.result.get('row', {}).get(key) == value for key, value in state.items())):
            return True
    return False

def _preparation(task, mode):
    operation = task.source_operation
    proof = mode['modeSourceProof']
    frozen = proof.get('preparation') or {}
    scope = proof.get('scope') or {}
    application = proof.get('applicability') or {}
    order = task.work_order
    version = operation.source_snapshot.get('frozenStep', {}).get('engineeringVersion') or {}
    _require(application.get('result') == 'REQUIRED'
        and application.get('formalApplicabilityValidated') is True
        and not application.get('conditionalExecution')
        and scope.get('companyId') == task.company_id
        and scope.get('productionPlanId') == order.production_plan_id
        and scope.get('routingStepId') == operation.effective_step_id
        and scope.get('routingVersionId') == operation.effective_routing_version_id
        and scope.get('operationId') == operation.operation_id
        and scope.get('manufacturingOutputId') == order.production_plan.planning_requirement.demand.manufacturing_output_id
        and proof.get('engineeringVersion') == {key: version.get(key) for key in VERSION_KEYS},
        '原任务的必经工序、生产计划或冻结工程版本依据待核。')
    row = preparation.OperationInputPreparationDraft.objects.filter(
        pk=frozen.get('recordId'), company_id=task.company_id,
    ).select_related('creation_write_request__source_identity').first()
    _require(row is not None, '缺少此任务原工序准备记录。')
    identity = row.creation_write_request.source_identity
    context = identity.audit_metadata.get('context')
    policy = is_quantity_basis(row.business_basis)
    _require(isinstance(context, dict) and context.get('exactScope') == scope
        and all(getattr(row, field) == scope.get(key) for key, field in preparation.SCOPE_FIELDS.items())
        and _hash(context) == row.context_hash == frozen.get('contextHash')
        and _hash(row.object_coverage) == row.objects_hash == frozen.get('objectsHash')
        and row.content_hash == _hash(preparation._content(row)) == frozen.get('contentHash')
        and row.revision == frozen.get('revision')
        and row.creation_write_request_id == frozen.get('writeRequestId')
        and identity.pk == frozen.get('sourceIdentityId'),
        '原工序准备的范围、版本或来源身份与任务冻结凭证不一致。')
    audits, _ = preparation._verify_persisted_history(
        row, {'context': context, 'quantity_policy': policy}, lambda _, load: load())
    _require([audit.pk for audit in audits] == frozen.get('auditIds'), '原工序准备审计与任务冻结凭证不一致。')
    semantics = frozen.get('capacitySemantics') or {}
    resolution = frozen.get('capacityResolution') or {}
    _require(resolution.get('valid') is True and semantics.get('valid') is True
        and semantics.get('meaningCode') == 'NON_QUANTIFIED'
        and semantics.get('quantitativeOccupancyAllowed') is False
        and semantics.get('independentDurationAllowed') is False,
        '缺少必经工序的不单独计量依据。')
    if policy:
        reference = context.get('quantityPolicyReferences') or {}
        reference_hashes = context.get('quantityPolicyReferenceProofs') or {}
        statistical_unit = (frozen.get('quantityPolicy') or {}).get('statisticalUomReference') or {}
        recorded_policy = quantity_policy_readback({
            'scope': scope, 'quantity_references': {'statisticalUomReference': statistical_unit},
        }, row)
        capacity_id = recorded_policy['capacityReference'].get('standardCapacityId')
        capacity = StandardCapacity.objects.filter(
            pk=capacity_id, company_id=task.company_id, product_type_id=scope['productTypeId'],
            operation_id=operation.operation_id, work_center_id=task.work_center_id,
            quantity=Decimal('0'), measurement_status='zero_capacity',
        ).select_related('work_center', 'uom').first()
        _require(resolution.get('code') == 'FORMAL_AUXILIARY_ZERO_REFERENCE'
            and recorded_policy == frozen.get('quantityPolicy')
            and reference.get('capacityReference', {}).get('standardCapacityId') == capacity_id
            and reference.get('statisticalUomReference', {}).get('routingStepId') == statistical_unit.get('sourceRoutingStepId')
            and capacity is not None and capacity.uom.company_id == task.company_id
            and reference_hashes.get('capacityRecordHash') == _proof_record_hash(capacity)
            and reference_hashes.get('statisticalUomProofHash') ==
                recorded_policy['statisticalUomReference'].get('proofHash'),
            '缺少与此任务和准备记录一致的原工作中心、配套产能或单位凭证。')
        original = _quantity_reference_operation(scope, operation.operation, capacity, lock=False)
        anchor_hash = (context.get('anchorHashes') or {}).get('operation')
        _require(anchor_hash == _proof_record_hash(original)
            or _audited_operation_anchor(operation.operation, capacity, anchor_hash, row.created_at),
            '无法按原工作中心、单位和计量方式还原准备记录的工序来源。')
    else:
        entries = [entry for entry in row.business_basis['entries'] if 'capacityRuling' in entry]
        entry = entries[-1] if entries else None
        _require(entry is not None and resolution.get('code') == 'CONFIRMED_ZERO'
            and frozen.get('quantityPolicy') is None
            and entry['capacityRuling']['rulingType'] == 'CONFIRM_ZERO'
            and entry['capacityRuling']['supersedesRevision'] + 1 == resolution.get('rulingRevision') == row.revision
            and entry['capacityRuling']['sourceProof'] == resolution.get('sourceProof'),
            '缺少此任务原矩阵与人工非计量裁决的匹配凭证。')
        kind = row.product_type
        preparation._validate_capacity_ruling(entry, {
            'kind': kind, 'native': {'step': operation.effective_step}, 'applicability': application,
        })

def read(task, start):
    from .operation_start_service import _verify_record

    mode = task_execution_mode(task, verify_current=False)
    _require(mode['executionMode'] == NON_QUANTIFIED_REQUIRED, '只回读已冻结的不单独计量任务。')
    _preparation(task, mode)
    snapshot = task.source_snapshot
    operation = task.source_operation
    selection, center, _ = selection_authority(operation)
    receipts = [item for item in precise_receipt_history(operation)
        if item['ref'] == snapshot.get('preciseOperationReceiptRef')]
    _require(selection is not None and center is not None
        and center.pk == task.work_center_id and center.company_id == task.company_id
        and selection['workshopId'] == task.workshop_id
        and selection['ref'] == snapshot.get('executionResourceSelectionRef')
        and selection['proofHash'] == snapshot.get('executionResourceSelectionHash')
        and selection['projectionVersion'] == snapshot.get('executionResourceSelectionVersion')
        and len(receipts) == 1 and receipts[0]['proofHash'] == snapshot.get('preciseOperationReceiptHash')
        and receipts[0]['projectionVersion'] == snapshot.get('preciseOperationReceiptVersion'),
        '缺少任务冻结的执行资源选择或逐工序接收凭证。')
    anchor, _ = validate_precise_receipt(operation, selection, receipts[0])
    _require(anchor.pk == task.receipt_id and anchor.snapshot_hash == snapshot.get('receiptSnapshotHash'),
        '原车间接收记录与任务冻结来源不一致。')
    _verify_record(start, task)
    source = deepcopy(start.start_qualification['sourceFacts'])
    _require(source.get('modeSourceHash') == mode['modeSourceHash'],
        '开工原审计的执行模式与派工冻结模式不一致。')
    source.update(historicalOnly=True, statusLabel='已核验原冻结工序、准备记录、资源、接收和开工凭证')
    return source

