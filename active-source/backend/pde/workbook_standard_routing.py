"""Workbook-backed standard routing, separate from exact order references."""
import json
from datetime import date
from functools import lru_cache
from pathlib import Path

from .models import ManufacturingApplicabilityScope, RoutingVersion

MARKER = "standardWorkbookSource"


@lru_cache(maxsize=1)
def workbook():
    return json.loads(Path(__file__).with_name("standard_routing_workbook_20261129.json").read_bytes())


def has_workbook_source(version):
    return isinstance(version.applicability, dict) and MARKER in version.applicability


def workbook_source(version, steps=None):
    """Return verified evidence for a workbook successor, or an explicit error."""
    data = workbook()
    route = version.routing
    source = version.applicability.get(MARKER) if isinstance(version.applicability, dict) else None
    if not isinstance(source, dict) or not route or route.company.code != data["companyCode"]:
        return None, "缺少与本法人匹配的已批准工作簿来源。"
    plan = data["routes"].get(route.routing_code)
    if (
        not plan or version.usage_purpose != "SHARED_DEFINITION"
        or route.applicability_scope != ManufacturingApplicabilityScope.PRODUCT_CATEGORY
        or source.get("sha256") != data["sha256"] or source.get("row") != plan["row"]
        or set(version.applicability) != {MARKER}
        or not version.effective_date or version.expire_date
    ):
        return None, "工作簿、路线适用范围和后续版本生效依据未一致。"
    predecessor_id = source.get("predecessorVersionId")
    predecessor = route.versions.filter(pk=predecessor_id, status="released", usage_purpose="SHARED_DEFINITION").first()
    lineage = version.origin_version
    if (
        predecessor is None or lineage is None or predecessor.revision >= version.revision
        or (predecessor.effective_date and predecessor.effective_date >= version.effective_date)
        or (predecessor.expire_date and predecessor.expire_date < version.effective_date)
        or (isinstance(predecessor.applicability, dict) and predecessor.applicability.get("manualStepApplicability"))
        or (lineage.pk != predecessor.pk
            and not (isinstance(lineage.applicability, dict) and lineage.applicability.get("manualStepApplicability")))
    ):
        return None, "前驱不是同路线已发布的通用标准。"
    if not steps:
        steps = list(version.steps.select_related("operation").order_by("sequence", "pk"))
    if [step.operation.code for step in steps] != plan["operations"] or any(
        not step.is_active or step.sequence != index or step.predecessor_sequences != ([index-1] if index>1 else [])
        for index,step in enumerate(steps,1)
    ):
        return None, "现有工序、顺序或前序关系与工作簿不一致。"
    from .routing_step_applicability_service import explicit_contract
    required_codes = {"PROC202609000033"}
    if route.routing_code.startswith("HYFB/"):
        required_codes.add("PROC202608000003")
    if route.routing_code.startswith("MQ/"):
        required_codes.add("PROC202608000005")
    if any(
        (explicit_contract(step) or {}).get("mode") != "MANDATORY"
        for step in steps if step.operation.code in required_codes
    ):
        return None, "工作簿本次明确的工序必须保留必经方式。"
    if version.status in {"draft", "reviewed"} and route.versions.filter(
        status="released", applicability__standardWorkbookSource__predecessorVersionId=predecessor_id,
    ).exclude(pk=version.pk).exists():
        return None, "通用标准前驱已有正式生效的后续版本，请从当前生效版继续。"
    return {**source, "sheet": data["sheet"], "routeCode": route.routing_code}, ""


def standard_versions(queryset, *, on_date=None):
    """Select by explicit effectivity and reviewed supersession, never revision rank."""
    on_date = on_date or date.today()
    candidates = []
    superseded = set()
    for row in queryset.filter(status="released").select_related("routing__company"):
        if row.usage_purpose == "TEST_BUSINESS" or (row.effective_date and row.effective_date > on_date):
            continue
        if row.expire_date and row.expire_date < on_date:
            continue
        if has_workbook_source(row):
            evidence, error = workbook_source(row)
            if not evidence:
                from .manufacturing_structure_service import ManufacturingStructureError
                raise ManufacturingStructureError("STANDARD_ROUTING_SOURCE_INVALID",error,{"versionId":row.pk})
            superseded.add(evidence["predecessorVersionId"])
        elif row.applicability:
            continue
        candidates.append(row)
    return [v for v in candidates if v.pk not in superseded]


def uses_workbook_step(step):
    """Workbook presence owns applicability for its explicit mandatory steps."""
    from .routing_step_applicability_service import explicit_contract
    version = step.routing_version
    if version.status != "released" or not has_workbook_source(version):
        return False
    marker = version.applicability[MARKER]
    data = workbook()
    route = version.routing
    row = data["routes"].get(route.routing_code) if route else None
    explicit = explicit_contract(step)
    return (
        row is not None and route.company.code == data["companyCode"]
        and isinstance(marker, dict) and marker.get("sha256") == data["sha256"]
        and marker.get("row") == row["row"]
        and 0 < step.sequence <= len(row["operations"])
        and row["operations"][step.sequence-1] == step.operation.code
        and bool(explicit and explicit["mode"] == "MANDATORY")
    )
