"""Order-line paint provenance and the persisted manufacturing routing release."""
from collections import defaultdict

from planning.models import Demand

from .manufacturing_structure_service import ManufacturingStructureError, ManufacturingStructureService
from .models import (
    EngineeringDerivedFact, OrderEngineeringBaselineItem, OrderEngineeringInstance,
    ProductDesignItem, ProductManufacturingOutput, RoutingStep,
)

CONTRACT = "PCE-ORDER-LINE-PAINT-ROUTING-V1"
PENDING_PAINT = "部件正式油漆依据待工程确认"


def state(status_code, label, **fields):
    return {"statusCode": status_code, "statusLabel": label, **fields}


def route_identity(route):
    return dict(routingId=route.pk, routingCode=route.routing_code, routingName=route.name)


def candidate_route(instance):
    if not instance:
        return state("NOT_AVAILABLE", "尚无订单工程工艺候选")
    try:
        result = ManufacturingStructureService.resolve_effective_routing(instance)
    except ManufacturingStructureError as exc:
        code = "CONFLICT" if exc.code.startswith("AMBIGUOUS") else "PENDING"
        return state(code, str(exc))
    return state("CANDIDATE", "当前候选工艺路线", **route_identity(result["routing"]),
                 sourceScope=result["resolved_scope"])


def _frozen_output(line, outputs, demand_output_ids):
    pinned_ids = demand_output_ids | ({line.manufacturing_output_id} if line.manufacturing_output_id else set())
    if len(pinned_ids) > 1:
        return None, state("CONFLICT", "同一订单行存在多个固定制造输出")
    if pinned_ids:
        selected = [row for row in outputs if row.pk in pinned_ids]
        if len(selected) != 1:
            return None, state("CONFLICT", "订单行固定制造输出与已发布工程范围不一致")
        output = selected[0]
    elif len(released := [row for row in outputs if row.release_status == "released_to_manufacturing"]) == 1:
        output = released[0]
    elif released:
        return None, state("CONFLICT", "订单行有多份已发布制造输出，尚缺唯一固定引用")
    else:
        return None, state("NOT_FROZEN", "该订单行尚无可核实的冻结路线")

    instance = output.order_engineering_instance
    document = output.engineering_document_version
    baseline = output.order_engineering_baseline
    calculation = output.engineering_calculation
    version = output.routing_version
    bom = output.bom_version
    company = line.sales_order.company_id
    if not (
        document and baseline and calculation and version.routing_id
        and instance.company_id == company and instance.sales_order_item_id == line.pk
        and baseline.sales_order_id == line.sales_order_id and baseline.company_id == company
        and baseline.status == "confirmed"
        and calculation.sales_order_item_id == line.pk and calculation.company_id == company
        and calculation.engineering_instance_id == instance.pk and calculation.status == "completed"
        and calculation.source_record_id == instance.source_record_id
        and document.status in {"released", "obsolete"}
        and document.order_engineering_instance_id == instance.pk
        and document.order_engineering_baseline_id == baseline.pk
        and document.engineering_calculation_id == calculation.pk
        and document.related_routing_id == version.pk and document.related_bom_id == bom.pk
        and bom.order_engineering_instance_id == instance.pk
        and bom.bom.company_id == company and bom.usage_purpose != "TEST_BUSINESS"
        and version.routing.company_id == company
        and version.status in {"released", "obsolete"} and version.usage_purpose != "TEST_BUSINESS"
        and (not line.engineering_document_version_id or line.engineering_document_version_id == document.pk)
    ):
        return None, state("CONFLICT", "冻结的制造输出、订单行与发布资料未对齐")
    return output, state("FROZEN", "已冻结路线", **route_identity(version.routing),
                         routingVersionId=version.pk, routingVersionName=version.routing_version,
                         routingRevision=version.revision, manufacturingOutputId=output.pk,
                         engineeringDocumentVersionId=document.pk, orderEngineeringInstanceId=instance.pk,
                         engineeringBaselineId=baseline.pk, engineeringCalculationId=calculation.pk,
                         bomVersionId=bom.pk)


def _source_fields(source, existing):
    return state("RECORDED" if existing.get("paintProcess") else "NOT_RECORDED",
                 "原表已登记" if existing.get("paintProcess") else "原表未登记油漆文字",
                 text=existing.get("paintProcess") or None,
                 sourceRecordId=source.get("recordId"), sourceAttributeId=source.get("attributeId"),
                 sourceNo=source.get("sourceNo"), sourceVersion=source.get("sourceVersion"),
                 sheet=source.get("rawSheet") or None, sourcePosition=source.get("externalSource") or None)


def _baseline_component(row):
    snapshot = row.content_snapshot
    return dict(designItemId=row.design_item_id, designItemNo=row.item_no_snapshot, name=row.item_name_snapshot,
                designRevisionId=row.design_revision_id, designRevision=row.design_revision_no,
                baselineItemId=row.pk, rawPaint=_source_fields(snapshot["source"], snapshot["designItem"]["existingDesignData"]))


def _current_component(row):
    source = row.source_record
    attribute = row.source_attribute
    return dict(designItemId=row.pk, designItemNo=row.item_no, name=row.item_name,
                designRevisionId=None, designRevision=None, baselineItemId=None,
                rawPaint=_source_fields({
                    "recordId":row.source_record_id, "attributeId":row.source_attribute_id,
                    "sourceNo":source.source_no if source else None,
                    "sourceVersion":source.source_version if source else None,
                    "rawSheet":attribute.raw_sheet if attribute else None,
                    "externalSource":attribute.external_source if attribute else None,
                }, row.existing_design_data),
                componentPaint=state("PENDING", PENDING_PAINT),
                productPaint=state("PENDING", "正式产品油漆分类待核"))


def _classification_facts(outputs, baseline_by_id):
    calculation_ids = [row.engineering_calculation_id for row in outputs]
    by_component = defaultdict(list)
    facts = EngineeringDerivedFact.objects.filter(
        canonical_field="PaintingProcessAreaQuantity", status="active",
        calculation__origin_calculation_id__in=calculation_ids,
        calculation__usage_purpose="PRODUCTION_USE", calculation__status="completed",
        rule__rule_code="PAINTING-PROCESS-VISIBLE-AREA", source_detail__status="succeeded",
    ).select_related("source_detail", "calculation", "rule").order_by("pk")
    output_by_calc = {row.engineering_calculation_id: row for row in outputs}
    for fact in facts:
        origin_id = fact.calculation.origin_calculation_id
        output = output_by_calc[origin_id]
        if (
            fact.calculation.company_id != output.order_engineering_instance.company_id
            or fact.calculation.engineering_instance_id != output.order_engineering_instance_id
            or fact.calculation.sales_order_item_id != output.order_engineering_instance.sales_order_item_id
            or fact.calculation.source_record_id != output.engineering_calculation.source_record_id
            or fact.source_detail.calculation_id != fact.calculation_id
            or fact.rule.company_id != fact.calculation.company_id
            or fact.trace.get("contractVersion") != "PCE-ENGINEERING-FACT-EXTENSION-V1"
            or fact.trace.get("baseEngineeringCalculationId") != origin_id
        ):
            continue
        for input_row in fact.source_detail.input_snapshot.get("sources", []):
            proof = input_row.get("metadataProof") or {}
            component = baseline_by_id.get(proof.get("baselineItemId"))
            if not component or (
                proof.get("sourceCalculationId"), proof.get("baselineId"), proof.get("designItemId"),
                proof.get("sourceAttributeId"), proof.get("sourceRecordId"), proof.get("designRevisionId"),
            ) != (
                origin_id, output.order_engineering_baseline_id, component.design_item_id,
                component.source_attribute_id, component.source_record_id, component.design_revision_id,
            ):
                continue
            by_component[component.pk].append(dict(
                factId=fact.pk, calculationId=fact.calculation_id, ruleId=fact.rule_id,
                ruleVersion=fact.trace.get("ruleVersion"), sourceFactId=proof.get("sourceFactId"),
                productPaintCode=fact.trace.get("ProductPaintingProcessCode"),
                componentPaintCode=fact.trace.get("PaintingProcessCode"),
            ))
    return by_component


def _component_paint(row, facts, product_type):
    result = _baseline_component(row)
    frozen_revision = row.content_snapshot.get("revision") or {}
    design = row.design_revision
    frozen_type_id = frozen_revision.get("paintProcessTypeId")
    if frozen_type_id and (
        not design or design.design_item_id != row.design_item_id
        or frozen_revision.get("id") != design.pk
        or design.paint_process_type_id != frozen_type_id
        or design.paint_process_type.company_id != row.baseline.company_id
    ):
        component_paint = state("CONFLICT", "冻结设计与正式部件油漆关系不一致")
    elif frozen_type_id:
        paint = design.paint_process_type
        component_paint = state("CONFIRMED", "已有正式部件油漆依据", code=paint.code, name=paint.name,
                                basis=dict(designRevisionId=design.pk, baselineItemId=row.pk),
                                classificationFacts=[f for f in facts if f["componentPaintCode"] == paint.code])
    else:
        component_paint = state("PENDING", PENDING_PAINT)

    codes = {f["productPaintCode"] for f in facts if f["productPaintCode"]}
    if len(codes) > 1:
        product_paint = state("CONFLICT", "同一冻结部件存在多项正式产品油漆分类")
    elif codes:
        code = next(iter(codes))
        name = product_type.name if product_type and code.split("/", 1)[0] == product_type.code else None
        product_paint = state("CONFIRMED", "已有正式产品油漆分类", code=code, name=name,
                              classificationFacts=[f for f in facts if f["productPaintCode"] == code])
    else:
        product_paint = state("PENDING", "正式产品油漆分类待核")
    return {**result, "componentPaint": component_paint, "productPaint": product_paint}


def order_paint_routing(order):
    lines = list(order.items.select_related("sales_order").order_by("line_no", "pk"))
    instances = {row.sales_order_item_id: row for row in OrderEngineeringInstance.objects.filter(
        company_id=order.company_id, sales_order_item__sales_order=order,
    ).select_related("selected_process_type", "product__category")}
    outputs = defaultdict(list)
    for output in ProductManufacturingOutput.objects.filter(
        order_engineering_instance__sales_order_item__sales_order=order,
        order_engineering_instance__company_id=order.company_id,
        release_subject_type="ORDER_ENGINEERED_PRODUCT", release_status__in=("released_to_manufacturing", "inactive"),
    ).select_related(
        "order_engineering_instance", "routing_version__routing", "engineering_document_version",
        "order_engineering_baseline", "engineering_calculation", "bom_version__bom",
    ).order_by("pk"):
        outputs[output.order_engineering_instance.sales_order_item_id].append(output)
    demand_output_ids = defaultdict(set)
    for line_id, output_id in Demand.objects.filter(
        sales_order_item__sales_order=order, status="confirmed", manufacturing_output_id__isnull=False,
    ).order_by().values_list("sales_order_item_id", "manufacturing_output_id"):
        demand_output_ids[line_id].add(output_id)
    selections = {line.pk: _frozen_output(line, outputs[line.pk], demand_output_ids[line.pk]) for line in lines}
    frozen_outputs = [output for output, _ in selections.values() if output is not None]

    baselines = defaultdict(list)
    for row in OrderEngineeringBaselineItem.objects.filter(
        baseline_id__in={output.order_engineering_baseline_id for output in frozen_outputs},
        design_item__sales_order_item__sales_order=order, design_item__company_id=order.company_id,
    ).select_related("design_item", "design_revision__paint_process_type", "baseline").order_by("pk"):
        baselines[(row.baseline_id, row.design_item.sales_order_item_id)].append(row)
    classification = _classification_facts(frozen_outputs, {
        row.pk: row for rows in baselines.values() for row in rows
    })
    steps_by_version = defaultdict(list)
    inconsistent_versions = set()
    for step in RoutingStep.objects.filter(
        routing_version_id__in={o.routing_version_id for o in frozen_outputs},
    ).select_related("operation").order_by("sequence", "pk"):
        if step.operation.company_id != order.company_id:
            inconsistent_versions.add(step.routing_version_id)
            continue
        steps_by_version[step.routing_version_id].append(dict(
            routingStepId=step.pk, sequence=step.sequence, operationId=step.operation_id,
            operationCode=step.operation.code, operationName=step.operation.name, active=step.is_active,
        ))
    current_components = defaultdict(list)
    unfrozen_ids = [line.pk for line in lines if selections[line.pk][1]["statusCode"] == "NOT_FROZEN"]
    for row in ProductDesignItem.objects.filter(
        company_id=order.company_id, sales_order_item_id__in=unfrozen_ids,
    ).select_related("source_record", "source_attribute").order_by("pk"):
        current_components[row.sales_order_item_id].append(_current_component(row))

    result = []
    for line in lines:
        instance = instances.get(line.pk)
        process = instance.selected_process_type if instance else None
        if process is not None and process.company_id != order.company_id:
            process = None
        output, frozen = selections[line.pk]
        components = current_components[line.pk]
        if output and (output.routing_version_id in inconsistent_versions or not steps_by_version[output.routing_version_id]):
            output = None
            frozen = state("CONFLICT", "冻结路线缺少本公司的完整工序结构")
        if output:
            frozen["steps"] = steps_by_version[output.routing_version_id]
            components = [_component_paint(row, classification[row.pk], process)
                          for row in baselines[(output.order_engineering_baseline_id, line.pk)]]
        result.append(dict(salesOrderItemId=line.pk, lineNo=line.line_no,
                           productName=line.customer_product_name,
                           productProcess=state("RECORDED", "已选产品工艺类型", code=process.code, name=process.name,
                                                sourceId=instance.pk) if process else state("PENDING", "产品工艺类型待核"),
                           candidateRouting=candidate_route(instance), frozenRouting=frozen, components=components))
    return dict(contractVersion=CONTRACT, salesOrderId=order.pk, orderNo=order.order_no,
                companyId=order.company_id, lines=result, businessWriteSideEffectCount=0)

