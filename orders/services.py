from datetime import timedelta, datetime

from dateutil.relativedelta import relativedelta
from django.db import transaction
from django.utils import timezone

from orders.dto import BlockDecision
from orders.exceptions import (
    AdvanceNotPaidException,
    AdvanceReturnException,
    LateCancelOrderException,
    NoAdvancePaidDateException,
    CancelConfirmedRemainingPaidException,
    RegisterViolationOrderStatusException,
    RegisterViolationOrderFullPaidException,
    RegisterViolationNotValidReason,
    RegisterViolationOccurredAtIsNaiveException,
    RegisterViolationTimeLowerOrderCreateTimeException,
    RegisterViolationFutureTimeException,
    RegisterViolationAlreadyExistsException,
)
from orders.models import Order, Violation, UserBlock
from payments.models import Payment
from reservations.services import (
    change_stocks_expired_quantity,
    get_order_and_order_item_obj,
    get_product_stocks,
)


def cancel_confirmed_order(order_id: int):
    with transaction.atomic():
        order_obj, order_obj_items = get_order_and_order_item_obj(
            order_id,
            "cancel"
        )
        payment_obj = get_payment_obj(order_obj)
        if payment_obj.remaining_paid:
            raise CancelConfirmedRemainingPaidException(order_obj.id)
        _, stocks_by_product_id = get_product_stocks(order_obj, order_obj_items)

        change_stocks_expired_quantity(order_obj_items, stocks_by_product_id)
        order_obj.status = Order.Status.CANCELLED
        order_obj.save()

        payment_obj.advance_refunded = True
        payment_obj.advance_refunded_at = timezone.now()
        payment_obj.save()


def get_payment_obj(order_obj: Order) -> Payment:
    try:
        payment_obj = Payment.objects.select_for_update().get(order=order_obj)
    except Payment.DoesNotExist:
        raise Payment.DoesNotExist("Payment not found")

    if not payment_obj.advance_paid:
        raise AdvanceNotPaidException(order_obj.id)

    if not payment_obj.advance_paid_at:
        raise NoAdvancePaidDateException(order_obj.id)

    if payment_obj.advance_refunded:
        raise AdvanceReturnException(order_obj.id)

    if timezone.now() > payment_obj.advance_paid_at + timedelta(hours=24):
        raise LateCancelOrderException(order_obj.id)

    return payment_obj


def register_violation(
    order_id: int,
    reason: str,
    occurred_at: datetime,
) -> None:
    with transaction.atomic():
        try:
            order_obj = Order.objects.select_for_update().get(id=order_id)
        except Order.DoesNotExist:
            raise Order.DoesNotExist("Order not found")

        if order_obj.status != Order.Status.CONFIRMED:
            raise RegisterViolationOrderStatusException(order_id, order_obj.status)

        try:
            order_payment = Payment.objects.select_for_update().get(order_id=order_id)
        except Payment.DoesNotExist:
            raise Payment.DoesNotExist("Payment not found")

        if order_payment.remaining_paid:
            raise RegisterViolationOrderFullPaidException(order_id)

        if reason not in Violation.Reason.values:
            raise RegisterViolationNotValidReason()

        validate_violation_occurred_at(occurred_at, order_obj.created_at)

        if Violation.objects.filter(order_id=order_id).exists():
            raise RegisterViolationAlreadyExistsException(order_id)

        Violation.objects.create(
            user_id=order_obj.customer_id,
            order=order_obj,
            reason=reason,
            occurred_at=occurred_at
        )


def validate_violation_occurred_at(
    occurred_at: datetime,
    order_created_at: datetime,
) -> None:
    if not timezone.is_aware(occurred_at):
        raise RegisterViolationOccurredAtIsNaiveException()

    if occurred_at < order_created_at:
        raise RegisterViolationTimeLowerOrderCreateTimeException()

    if occurred_at > timezone.now():
        raise RegisterViolationFutureTimeException()


def determine_block_duration(user_id: int) -> BlockDecision | None:
    current_datetime = timezone.now()
    three_months_ago_datetime = current_datetime - relativedelta(months=3)

    violations_ids = Violation.objects.filter(
        user_id=user_id,
        occurred_at__gte=three_months_ago_datetime,
        block_link__isnull=True,
    ).order_by(
        "occurred_at",
        "id"
    ).values_list("id", flat=True)[:3]
    if len(violations_ids) < 3:
        return None
    violations_ids = tuple(violations_ids)

    user_durations_blocks = list(
        UserBlock.objects.filter(user_id=user_id).values_list("duration", flat=True)
    )
    if UserBlock.Durations.PERMANENT in user_durations_blocks:
        return None

    count_month_duration = user_durations_blocks.count(UserBlock.Durations.MONTH)
    if count_month_duration < 3:
        block_decision = BlockDecision(
            UserBlock.Durations.MONTH,
            violations_ids,
        )
        return block_decision

    count_year_duration = user_durations_blocks.count(UserBlock.Durations.YEAR)
    if count_year_duration < 1:
        block_decision = BlockDecision(
            UserBlock.Durations.YEAR,
            violations_ids,
        )
    else:
        block_decision = BlockDecision(
            UserBlock.Durations.PERMANENT,
            violations_ids,
        )
    return block_decision








