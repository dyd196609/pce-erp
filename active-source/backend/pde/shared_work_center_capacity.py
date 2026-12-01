"""Date-effective shared capacity. Order quantities remain native allocations."""
from datetime import date
from decimal import Decimal, InvalidOperation


POLICY = "sharedDailyCapacity"
CONTRACT = "PCE-SHARED-WORK-CENTER-DAY-V1"


def policy_fact(center, on_date):
    if center is None or not center.is_active:
        return None
    policy = center.capacity_policy
    raw = policy.get(POLICY) if isinstance(policy, dict) else None
    if not isinstance(raw, dict) or raw.get("contractVersion") != CONTRACT:
        return None
    try:
        start = date.fromisoformat(raw["effectiveFrom"])
        end = date.fromisoformat(raw["effectiveTo"]) if raw.get("effectiveTo") else None
        rate = Decimal(str(raw["quantity"]))
        minutes = raw["standardDayMinutes"]
        operations = raw["operationIds"]
        products = raw["productTypeIds"]
        uom = raw["uomId"]
        work_system = raw["standardWorkSystemId"]
        reference = raw["approvalReference"]
        if (
            not rate.is_finite() or rate <= 0 or not isinstance(reference, str) or not reference.strip()
            or any(type(value) is not int or value <= 0 for value in (uom, minutes, work_system))
            or minutes > 1440 or end is not None and end < start
            or any(not isinstance(ids, list) or not ids or
                any(type(value) is not int or value <= 0 for value in ids) or sorted(set(ids)) != ids
                for ids in (operations, products))
        ):
            return None
    except (KeyError, TypeError, ValueError, InvalidOperation):
        return None
    if start > on_date or end is not None and end < on_date:
        return None
    if (center.effective_from and center.effective_from > on_date
            or center.effective_to and center.effective_to < on_date):
        return None
    return {**raw, "companyId": center.company_id, "workCenterId": center.pk,
            "workCenterCode": center.code, "quantity": str(rate), "timeUnit": "DAY"}


def is_shared_reference(row):
    conditions = getattr(row, "conditions", None)
    return isinstance(conditions, dict) and conditions.get(POLICY) == CONTRACT


def shared_capacity_fact(row, on_date):
    if (not is_shared_reference(row) or not row.is_active or not row.effective_from
            or on_date < row.effective_from or row.effective_to and on_date > row.effective_to):
        return None
    fact = policy_fact(row.work_center, on_date)
    if not fact or (
        row.company_id != fact["companyId"] or row.uom_id != fact["uomId"]
        or row.resource_scope != "work_center" or row.equipment_id is not None
        or row.operation_id not in fact["operationIds"] or row.product_type_id not in fact["productTypeIds"]
        or row.quantity != Decimal(fact["quantity"]) or row.measurement_status != "measured"
        or row.effective_from != date.fromisoformat(fact["effectiveFrom"])
    ):
        return None
    return fact


ORDER_DECISION = "orderCapacityDecision"
PHASE_SUM_RULE = "PREPARATION_PLUS_TRANSFER"
EXECUTION_MEASUREMENT = "executionMeasurement"
NON_SEPARATE_MEASUREMENT = "NOT_SEPARATELY_MEASURED"
EXECUTION_MEASUREMENT_LABEL = "投产量、完成量均不单独计量"


def execution_measurement_spec(conditions):
    decision = conditions.get(ORDER_DECISION) if isinstance(conditions, dict) else None
    value = decision.get(EXECUTION_MEASUREMENT) if isinstance(decision, dict) else None
    required = {"effectiveFrom", "approvalReference", "plannedQuantityMode", "completedQuantityMode"}
    if (not isinstance(value, dict) or not required <= set(value) <= required | {"continuationSnapshotHash"}
            or value["plannedQuantityMode"] != NON_SEPARATE_MEASUREMENT
            or value["completedQuantityMode"] != NON_SEPARATE_MEASUREMENT):
        return None
    reference = value.get("approvalReference")
    snapshot = value.get("continuationSnapshotHash")
    if (not isinstance(reference, str) or not reference.strip() or
            snapshot is not None and (not isinstance(snapshot, str) or len(snapshot) != 64
                or any(char not in "0123456789abcdef" for char in snapshot))):
        return None
    try:
        date.fromisoformat(value["effectiveFrom"])
    except (KeyError, TypeError, ValueError):
        return None
    return value


def execution_measurement_fact(row, order_date, *, continuation_snapshot_hash=None):
    """Authoritative quantity policy, separate from the historical time-basis projection."""
    spec = execution_measurement_spec(row.conditions)
    if spec is None:
        return None
    start = date.fromisoformat(spec["effectiveFrom"])
    decision = order_capacity_fact(row, max(order_date, start))
    if (not decision or decision.get("quantified") is not False
            or (decision.get("workTimeRule") or {}).get("mode") != PHASE_SUM_RULE
            or row.operation.work_center_id != row.work_center_id
            or row.work_center.code not in {"WC008", "WC009"}
            or row.company.code != "COMP001" or start < row.effective_from):
        return None
    historical = order_date < start
    if historical and (not continuation_snapshot_hash
            or spec.get("continuationSnapshotHash") != continuation_snapshot_hash):
        return None
    result = {key: spec[key] for key in ("approvalReference", "effectiveFrom", "plannedQuantityMode", "completedQuantityMode")}
    result.update(companyId=row.company_id, operationId=row.operation_id, workCenterId=row.work_center_id,
        productTypeId=row.product_type_id, standardCapacityId=row.pk, standardCapacityCode=row.code,
        statusLabel=EXECUTION_MEASUREMENT_LABEL)
    if historical:
        result["continuationSnapshotHash"] = continuation_snapshot_hash
    return result


def order_capacity_spec(conditions):
    value = conditions.get(ORDER_DECISION) if isinstance(conditions, dict) else None
    if (not isinstance(value, dict) or set(value) - {"approvalReference", "replacesStandardCapacityId", "workTimeRule", EXECUTION_MEASUREMENT}
            or not isinstance(value.get("approvalReference"), str) or not value["approvalReference"].strip()):
        return None
    previous = value.get("replacesStandardCapacityId")
    if previous is not None and (type(previous) is not int or previous <= 0):
        return None
    rule = value.get("workTimeRule")
    if rule is not None and (not isinstance(rule, dict) or set(rule) != {"mode", "approvalReference"}
            or rule["mode"] != PHASE_SUM_RULE or not isinstance(rule["approvalReference"], str)
            or not rule["approvalReference"].strip()):
        return None
    if EXECUTION_MEASUREMENT in value and (rule is None or execution_measurement_spec(conditions) is None):
        return None
    return {key: item for key, item in value.items() if key != EXECUTION_MEASUREMENT}


def order_capacity_fact(row, on_date):
    spec = order_capacity_spec(getattr(row, "conditions", None))
    if (spec is None or not row.is_active or not row.effective_from or row.effective_from > on_date
            or row.effective_to and on_date > row.effective_to or row.resource_scope != "work_center"
            or row.equipment_id is not None or row.time_basis != "day" or row.time_basis_quantity != 1
            or row.time_unit != "DAY" or not row.product_type_id or not row.work_center_id or not row.operation_id
            or row.operation.calculation_uom_id != row.uom_id):
        return None
    if row.measurement_status == "measured" and row.quantity is not None and row.quantity > 0 and not spec.get("workTimeRule"):
        return {**spec, "effectiveFrom": row.effective_from.isoformat(), "quantified": True}
    if row.measurement_status == "not_determinable" and row.quantity is None:
        return {**spec, "effectiveFrom": row.effective_from.isoformat(), "quantified": False}
    return None


def for_step(rows, version, operation_id, on_date, *, order_date=None):
    """Apply the new resource only to the approved standard and its new orders."""
    from .workbook_standard_routing import has_workbook_source

    rows = [row for row in rows if row.operation_id == operation_id]
    order_date = order_date or on_date
    decided = [row for row in rows if row.operation_id == operation_id and order_capacity_fact(row, on_date)
        and row.effective_from <= order_date]
    if decided:
        return decided
    native = [row for row in rows if not is_shared_reference(row) and ORDER_DECISION not in (row.conditions or {})]
    if (not isinstance(getattr(version, "applicability", None), dict)
            or not has_workbook_source(version) or not version.effective_date or version.effective_date > on_date):
        return native
    shared = [row for row in rows if row.operation_id == operation_id and is_shared_reference(row)
        and row.effective_from and row.effective_from <= on_date
        and (not row.effective_to or on_date <= row.effective_to)]
    return shared or native


def historical_auxiliary_unit_matches(row):
    """An earlier zero reference keeps its original unit and import identity."""
    center = getattr(row.operation, "work_center", None)
    raw = (center.capacity_policy or {}).get(POLICY, {}) if center else {}
    previous = raw.get("previousAuxiliaryUnits", {}) if isinstance(raw, dict) else {}
    return (
        raw.get("contractVersion") == CONTRACT
        and row.measurement_status == "zero_capacity" and row.quantity == 0
        and row.uom_id == previous.get(str(row.operation_id))
        and row.operation.calculation_uom_id == raw.get("uomId")
        and row.work_center_id != row.operation.work_center_id
    )


def time_basis_for_shared_capacity(fact, preparation_days, transfer_days):
    """Use the confirmed net standard day and the step's original phase days."""
    def phase(days):
        return {"clock": "STANDARD_CAPACITY_DAY", "unit": "DAY", "value": str(days),
                "basisReference": fact["approvalReference"],
                "standardDayMinutes": str(fact["standardDayMinutes"]),
                "occupancy": "WORK_TIME_ONLY", "interruptible": True, "parallel": False}

    return {
        "standardDaySource": "WORK_SYSTEM_REVISION",
        "standardPattern": "NORMAL",
        "conversionMode": "LINEAR_NET_MINUTES",
        "linearApproved": True,
        "businessBasis": fact["approvalReference"],
        "approvalBasis": fact["approvalReference"],
        "processing": {"interruptible": True, "overtimeAllowed": True},
        "preparation": phase(preparation_days),
        "transfer": phase(transfer_days),
    }
