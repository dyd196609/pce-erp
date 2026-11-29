"""Read-only entry points for the sales workbench and product design."""
from django.db import DatabaseError, transaction
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from sales.models import SalesOrder
from sales.read_scope import restrict_orders
from sales.views import SalesBaseView, envelope
from system.authorization import AuthorizationService
from system.models import RolePermission

from .models import ProductDesignItem
from .order_paint_routing import order_paint_routing

ENGINEERING_ACTIONS = ("production.engineering.calculation.view", "production.engineering.design_approval.submit")


def _read(order, respond):
    try:
        with transaction.atomic():
            result = order_paint_routing(order)
    except DatabaseError:
        return respond(error_code="PAINT_ROUTING_READ_FAILED", message="油漆与冻结路线读取失败。", status=503)
    return respond(result=result)


def _sales_response(result=None, error_code=None, message=None, status=200):
    return envelope({"paintRouting": result} if result else {},
                    {"code": error_code, "message": message} if error_code else None, status)


def _engineering_response(result=None, error_code=None, message=None, status=200):
    if error_code:
        return Response({"code": error_code, "message": message, "factSource": "server",
                         "factLoadStatus": "read_failed" if status >= 500 else "blocked"}, status=status)
    return Response({"paintRouting": result, "factSource": "server", "factLoadStatus": "loaded"})


class SalesOrderPaintRoutingView(SalesBaseView):
    def get(self, request, order_id):
        _, denied = self.authorize(request, "sales.order.view")
        if denied:
            return denied
        scope = SalesOrder.objects.filter(company_id=request.user.company_id, pk=order_id)
        order = restrict_orders(scope, request.user).first()
        if order:
            return _read(order, _sales_response)
        if scope.exists():
            return _sales_response(error_code="SALES_VIEW_SCOPE_DENIED", message="当前查看授权不覆盖此订单。", status=403)
        return _sales_response(error_code="SALES_ORDER_NOT_FOUND", message="销售订单不存在。", status=404)


class EngineeringOrderPaintRoutingView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        decisions = [
            AuthorizationService.decide(user=user, action_code=action,
                organization_id=user.company_id, business_object={"organizationId": user.company_id})
            for action in ENGINEERING_ACTIONS
        ]
        allowed_actions = [decision["actionCode"] for decision in decisions if decision["allowed"]]
        if not allowed_actions:
            return _engineering_response(error_code=decisions[0]["decisionCode"],
                                         message=decisions[0]["reason"], status=403)
        order_no = request.query_params.get("orderNo", "").strip()
        if not order_no:
            return _engineering_response(error_code="ORDER_CONTEXT_REQUIRED", message="请选择要核对的销售订单。", status=400)
        order = SalesOrder.objects.filter(company_id=user.company_id, order_no=order_no).first()
        if not order or not ProductDesignItem.objects.filter(
            company_id=user.company_id, sales_order_item__sales_order=order,
        ).exists():
            return _engineering_response(error_code="PRODUCT_DESIGN_ORDER_NOT_FOUND",
                                         message="当前公司没有该订单的产品设计记录。", status=404)
        if not user.is_superuser:
            roles = set(RolePermission.objects.filter(permission__code__in=allowed_actions).values_list("role__code", flat=True))
            assigned = AuthorizationService.authority_evidence(user, user.company_id)
            covered = any(
                row.role_code in roles and (
                    row.scope_code in {"ALL", "ORGANIZATION"}
                    or row.scope_code == "DEPARTMENT" and row.department_id and row.department_id == str(order.department_id)
                    or row.scope_code == "SELF" and order.created_by_id == user.pk
                )
                for row in assigned
            )
            if not covered:
                return _engineering_response(error_code="ENGINEERING_VIEW_SCOPE_DENIED",
                                             message="当前工程查看授权不覆盖此订单。", status=403)
        return _read(order, _engineering_response)

