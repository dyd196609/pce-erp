"""Saved cut-batch preparation, scoped to the existing output confirmer."""
from decimal import Decimal
import re

from django.db import transaction
from masterdata.models import ExternalIdentity, MasterDataWriteRequest
from system.models import OrganizationOperatingAuditRecord
from workflow_runtime.models import BusinessStateTransition
from workflow_runtime.state_transitions import record_projected_business_transition

from .formal_scheduling_service import _writer_lock
from .mes_test_source_bridge import record_audit
from .operation_handover_core import _hash, actor_for, fail, intent, payload_guard, qualify, strict_id, text
from .operation_handover_models import OperationOutputEvidence
from .operation_output_contract import ACTIONS, GET_PATH, action_contract
from .services import PlanningBusinessError
from .workshop_task_models import ProductionWorkshopTask

OBJECT = 'OperationOutputBatchManifest'
ACTION = 'production.operation.output.manifest.save'
SOURCE = 'MES_OUTPUT_PHYSICAL_BATCH'
CONTRACT = 'PCE-MES-OUTPUT-BATCH-MANIFEST-V1'
CONFIRM = ACTIONS['confirm'][0]
FIELDS = {'taskId', 'expectedVersion', 'expectedSourceSnapshotHash', 'expectedAssignmentHash',
    'expectedStartId', 'expectedStartSnapshotHash', 'expectedReleaseRevision', 'expectedProductionRevision',
    'uomId', 'reportAllocations', 'batchLabel', 'range', 'items', 'reason', 'idempotencyKey'}


def required(task):
    if not task or task.execution_mode != 'QUANTIFIED' or not task.workload_uom_id:
        return False
    operation = task.source_operation
    origin = operation.source_snapshot.get('frozenStep', {}).get('engineeringVersion') or {}
    return bool(operation.sequence == 1 and operation.operation.code == 'PROC202608000001'
        and task.workload_uom.code == 'm2' and origin.get('effectiveManufacturingOutputId')
        and origin.get('mainCalculationId') and task.work_order.source_snapshot.get('demandId'))


def _origin(task):
    order = task.work_order
    frozen_order = order.source_snapshot
    plan = order.production_plan
    demand = plan.planning_requirement.demand
    frozen_operation = task.source_operation.source_snapshot['frozenStep']['engineeringVersion']
    from .order_batch_service import verify_batch

    output = demand.manufacturing_output
    proof = verify_batch(demand)
    if (frozen_order.get('productionPlanId') != plan.pk or frozen_order.get('demandId') != demand.pk
            or frozen_order.get('salesOrderItemId') != demand.sales_order_item_id or not proof or not proof['active']
            or not output or frozen_operation.get('originalManufacturingOutputId') != output.pk
            or demand.sales_order_item.sales_order.company_id != task.company_id):
        fail('OUTPUT_MANIFEST_SOURCE_CHANGED', '冻结工单、生产需求、工程输出或订单行与本次批次清单不一致。')
    return {'companyId':task.company_id, 'workOrderId':order.pk, 'workOrderNo':order.no,
        'workOrderSnapshotHash':order.snapshot_hash, 'productionPlanId':plan.pk, 'productionPlanNo':plan.plan_no,
        'manufacturingDemandId':demand.pk, 'manufacturingBatch':demand.demand_no, 'manufacturingBatchAuditId':proof['auditId'],
        'salesOrderItemId':demand.sales_order_item_id, 'manufacturingOutputId':output.pk,
        'engineeringVersion':frozen_operation}


def _clean_text(value, limit, label):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit:
        fail('OUTPUT_MANIFEST_INVALID', f'请填写1至{limit}字的{label}。', 400)
    return value.strip()


def _parts(lines):
    if not isinstance(lines, list) or not 1 <= len(lines) <= 80:
        fail('OUTPUT_MANIFEST_INVALID', '请登记1至80行实际板件明细。', 400)
    total = Decimal(0)
    parts = []
    for line in lines:
        if not isinstance(line, dict) or set(line) != {'part', 'lengthMm', 'widthMm', 'pieces'}:
            fail('OUTPUT_MANIFEST_INVALID', '每行必须包含板件名称、长宽毫米数和件数。', 400)
        part = _clean_text(line['part'], 120, '板件名称')
        length, width = line['lengthMm'], line['widthMm']
        pieces = line['pieces']
        if (any(not isinstance(v, str) or len(v) > 12 or not re.fullmatch(r'(?:0|[1-9][0-9]*)(?:\.[0-9]{1,3})?', v)
                or not 0 < Decimal(v) <= 100000 for v in (length, width))
                or type(pieces) is not int or not 1 <= pieces <= 100000):
            fail('OUTPUT_MANIFEST_INVALID', '板件长宽须为正毫米数，件数须为正整数。', 400)
        area = Decimal(length) * Decimal(width) * pieces / Decimal(1000000)
        total += area
        parts.append({'part':part, 'lengthMm':length, 'widthMm':width, 'pieces':pieces, 'area':text(area)})
    return parts, total


def _ledger(task, object_id=None):
    rows = MasterDataWriteRequest.objects.filter(organization_id=task.company_id, action_code=ACTION,
        entity_type=OBJECT, audit_metadata__taskId=task.pk, status='COMMITTED').select_related('source_identity')
    return rows.filter(target_entity_id=str(object_id)) if object_id is not None else rows


def _read(row, task):
    data = row.result
    identity = row.source_identity
    audit = OrganizationOperatingAuditRecord.objects.filter(pk=data.get('auditId'), action_code=ACTION,
        organization_id=task.company_id, target_type=OBJECT, target_id=identity.pk).first()
    event = BusinessStateTransition.objects.filter(object_type=OBJECT, object_id=identity.pk).first()
    manifest = data.get('manifest')
    if (not isinstance(manifest, dict) or data.get('manifestHash') != _hash(manifest)
            or manifest.get('contractVersion') != CONTRACT or manifest.get('taskId') != task.pk
            or manifest.get('origin', {}).get('companyId') != task.company_id
            or manifest.get('origin', {}).get('workOrderId') != task.work_order_id
            or row.audit_metadata != {'actorId':manifest.get('registeredById'), 'taskId':task.pk}
            or identity.organization_id != task.company_id or identity.source_system != SOURCE
            or identity.source_type != 'INTERNAL' or identity.mapping_status != 'MATCH'
            or identity.source_object_type != ACTION or identity.target_entity_type != 'ProductionWorkshopTask'
            or identity.target_entity_id != str(task.pk) or identity.source_fingerprint != data['manifestHash']
            or identity.external_id != manifest['batchLabel'].casefold() or row.target_entity_id != str(identity.pk)
            or manifest.get('taskSourceHash') != task.source_snapshot_hash
            or manifest.get('operationSnapshotHash') != task.source_operation.snapshot_hash
            or not audit or audit.actor_id != manifest['registeredById']
            or audit.after_snapshot.get('state') != {k:v for k,v in data.items() if k!='auditId'}
            or not event or event.audit_reference != f'OrganizationOperatingAuditRecord:{audit.pk}'
            or event.action_code != ACTION or event.operator_id != audit.actor_id or event.target_state != 'saved'
            or event.source_state != '' or event.version != 1):
        fail('OUTPUT_MANIFEST_PROOF_UNVERIFIED', '已保存清单的来源、审计或状态凭证未通过核验。')
    return {**manifest, 'id':identity.pk, 'reference':f'MF-{identity.pk:08d}',
        'manifestHash':data['manifestHash'], 'auditId':audit.pk, 'createdAt':audit.created_at.isoformat(),
        'statusLabel':'已保存'}


def _confirmed(task, object_id):
    return OperationOutputEvidence.objects.filter(company_id=task.company_id, task_id=task.pk,
        status='confirmed', scope_manifest__manifestId=object_id).exists()


def selection(actor, ctx):
    task = ctx['task'] if ctx else None
    if not required(task):
        return None
    access = qualify(actor, CONFIRM, task.work_center_id, 'ProductionWorkshopTask', task.pk, required=False)
    action = {**action_contract('confirm'), 'key':'manifest.save', 'displayName':'保存批次清单',
        'apiPath':GET_PATH + 'manifests/', 'preparationActionCode':ACTION}
    action.update(enabled=False, disabledReason='；'.join(access['missingItems']))
    facts = {'required':True, 'source':None, 'action':action, 'manifests':[]}
    if not access['ready']:
        return facts
    from .operation_output_service import _coverage

    try:
        facts['source'] = _origin(task)
    except PlanningBusinessError as error:
        action['disabledReason'] = error.message
    else:
        action['enabled'] = bool(ctx['start'] and ctx['records'])
        action['disabledReason'] = '' if action['enabled'] else '须先有本任务真实开工及正式报工。'
    for row in _ledger(task).order_by('pk'):
        saved = _read(row, task)
        used = _confirmed(task, saved['id'])
        reason = '已确认产出' if used else action['disabledReason']
        if not reason and (saved['origin'] != facts['source']
                or saved['startSnapshotHash'] != ctx['snapshot']['startSnapshotHash']):
            reason = '冻结业务来源或开工凭证已变化'
        if not reason:
            report_allocations = [{key: part[key] for key in ('reportId', 'startAtom', 'endAtom')}
                for part in saved['coverage']]
            try:
                coverage, _ = _coverage(ctx, {'reportAllocations':report_allocations})
            except PlanningBusinessError as error:
                reason = error.message
            else:
                if coverage != saved['coverage']:
                    reason = '原正式报工的凭证或分量已变化'
        facts['manifests'].append({**saved, 'available':not reason, 'disabledReason':reason})
    return facts


def save(*, user, payload):
    from .operation_output_authority import task_context, read_task_quantity_account
    from .operation_output_service import _coverage, _expect
    from .operation_handover_models import OperationQuantityAccount

    payload_guard(payload,FIELDS,FIELDS)
    task_id = strict_id(payload['taskId'],'正式任务')
    actor = actor_for(user)
    with transaction.atomic():
        _writer_lock(actor)
        task = ProductionWorkshopTask.objects.filter(pk=task_id,company_id=actor.company_id,status='dispatched').first()
        if not required(task):
            fail('OUTPUT_MANIFEST_TASK_DENIED', '本公司当前任务无适用的首道开料清单来源。', 403)
        q = qualify(actor, CONFIRM, task.work_center_id, 'ProductionWorkshopTask', task.pk)
        qualify(actor, ACTIONS['read'][0], task.work_center_id, 'ProductionWorkshopTask', task.pk)
        digest, replay = intent(actor,ACTION,task.pk,payload)
        if replay:
            return _read(replay,task),False
        ctx = task_context(task,actor)
        account = OperationQuantityAccount.objects.filter(task=task,company_id=actor.company_id).first()
        if account is None:
            account = OperationQuantityAccount(task=task,company_id=actor.company_id)
        if not ctx['start'] or not read_task_quantity_account(task,actor,context=ctx)['ready']:
            fail('OUTPUT_MANIFEST_CURRENT_BLOCKED', '须先有本单实际开工、报工并通过原产出准入。')
        _expect(ctx,payload,account)
        batch = _clean_text(payload['batchLabel'],160,'真实产出批次标识')
        scope = _clean_text(payload['range'],300,'准确实物范围')
        origin = _origin(task)
        if (batch.casefold() == origin['manufacturingBatch'].casefold()
                or OperationOutputEvidence.objects.filter(company_id=actor.company_id,batch_label__iexact=batch).exists()
                or ExternalIdentity.objects.filter(organization_id=actor.company_id,source_system=SOURCE,
                    source_type='INTERNAL',source_object_type=ACTION,external_id=batch.casefold()).exists()):
            fail('OUTPUT_MANIFEST_BATCH_EXISTS', '实际产出批次标识已使用，或与上游制造批次相同。请回读已保存清单。')
        parts, amount = _parts(payload['items'])
        coverage, covered = _coverage(ctx,payload)
        if amount != covered:
            fail('OUTPUT_MANIFEST_QUANTITY_MISMATCH', '实际板件净面积合计须等于本次正式报工分量。')
        manifest={'contractVersion':CONTRACT,'taskId':task.pk,'taskNo':task.no,'taskSourceHash':task.source_snapshot_hash,
            'operationSnapshotHash':task.source_operation.snapshot_hash, 'startId':ctx['start'].pk,
            'startSnapshotHash':ctx['snapshot']['startSnapshotHash'], 'origin':origin,
            'batchLabel':batch,'range':scope,'items':parts,'coverage':coverage,
            'quantity':text(amount),'uomId':ctx['unit'].pk,'uomLabel':ctx['unit'].name,'registeredById':actor.pk}
        manifest_hash = _hash(manifest)
        identity = ExternalIdentity.objects.create(organization_id=actor.company_id,source_system=SOURCE,
            source_type='INTERNAL',source_object_type=ACTION,external_id=batch.casefold(),
            target_entity_type='ProductionWorkshopTask',target_entity_id=str(task.pk),
            mapping_status='MATCH',source_fingerprint=manifest_hash)
        reason=payload['reason'].strip()
        data={'manifest':manifest,'manifestHash':manifest_hash}
        audit=record_audit(user=actor,action_code=ACTION,target=identity,target_type=OBJECT,target_no=f'MF-{identity.pk:08d}',
            before={},after=data,authorization=q['authorization'],reason=reason,work_order=task.work_order)
        data = {**data, 'auditId':audit.pk}
        record_projected_business_transition(object_type=OBJECT,object_id=identity.pk,source_state='',target_state='saved',
            action_code=ACTION,operator=actor,reason=reason,audit_reference=f'OrganizationOperatingAuditRecord:{audit.pk}',
            allowed_transitions={('', 'saved')})
        row=MasterDataWriteRequest.objects.create(organization_id=actor.company_id,action_code=ACTION,entity_type=OBJECT,
            idempotency_key=payload['idempotencyKey'],request_hash=digest,status='COMMITTED',source_identity=identity,
            target_entity_id=str(identity.pk),result=data,audit_metadata={'actorId':actor.pk,'taskId':task.pk})
        return _read(row,task),True


def resolve_confirmation(ctx, supplied, label, coverage, amount):
    task = ctx['task']
    record_id = supplied.get('manifestId')
    if record_id is None and not required(task):
        return supplied
    if type(record_id) is not int or record_id < 1:
        fail('OUTPUT_MANIFEST_REQUIRED', '请先保存并选择本任务、当前报工分量的实际批次清单。', 400)
    row = _ledger(task, record_id).first()
    if row is None:
        fail('OUTPUT_MANIFEST_NOT_VISIBLE', '所选清单不属于本公司、本工单和本任务。', 403)
    saved = _read(row,task)
    if _confirmed(task, record_id):
        fail('OUTPUT_MANIFEST_ALREADY_USED', '该清单已被正式产出确认引用，请回读原产出。')
    if (saved['batchLabel'] != label or saved['reference'] != supplied.get('reference')
            or saved['range'] != supplied.get('range') or saved['origin'] != _origin(task)
            or saved['startId'] != ctx['start'].pk or saved['startSnapshotHash'] != ctx['snapshot']['startSnapshotHash']
            or saved['coverage'] != coverage or Decimal(saved['quantity']) != amount or saved['uomId'] != ctx['unit'].pk):
        fail('OUTPUT_MANIFEST_SCOPE_MISMATCH', '批次清单与本任务冻结来源、正式报工或本次选定分量不一致。')
    result = {'reference':saved['reference'], 'range':saved['range'], 'manifestId':record_id,
        'manifestHash':saved['manifestHash'], 'manifestAuditId':saved['auditId'],
        'manifestSource':saved['origin'], 'items':saved['items']}
    if 'inputPurpose' in supplied:
        result['inputPurpose'] = supplied['inputPurpose']
    return result
