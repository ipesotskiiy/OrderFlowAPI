from decimal import Decimal


class InvalidOrderStatusForPaymentException(Exception):
    def __init__(self):
        self.message = "Orders with status Reserved only can be paid"

    def __str__(self) -> str:
        return self.message


class OrderHasPaymentException(Exception):
    def __init__(self, order_id: int):
        self.message = f"Order {order_id} already has payment"

    def __str__(self) -> str:
        return self.message


class PaymentPartException(Exception):
    def __init__(
        self,
        full_sum: Decimal,
        advance: Decimal,
        remaining: Decimal,
    ):
        self.message = (
            f"Payment amounts must be greater than zero."
            f"Your parts: full sum {full_sum}, advance: {advance}, "
            f"remaining: {remaining}"
        )

    def __str__(self) -> str:
        return self.message


class DoubleAdvancePaidException(Exception):
    def __init__(self):
        self.message = "Advance already paid"

    def __str__(self) -> str:
        return self.message


class ConfirmationTimeExpiredException(Exception):
    def __init__(self, order_obj_id):
        self.message = f"Order {order_obj_id} confirmation time has expired."

    def __str__(self) -> str:
        return self.message


class OrderStatusConfirmRemainingException(Exception):
    def __init__(self, order_id: int):
        self.message = f"Order {order_id} not confirmed"

    def __str__(self) -> str:
        return self.message


class PaymentNotConfirmAdvanceException(Exception):
    def __init__(self):
        self.message = ("You cannot confirm remaining payment "
                        "because you can't paid advance")

    def __str__(self) -> str:
        return self.message


class ConfirmRemainingAdvanceRefundedException(Exception):
    def __init__(self):
        self.message = ("You cannot confirm remaining payment "
                        "because advance was return")

    def __str__(self) -> str:
        return self.message


class ConfirmDoubleRemainingException(Exception):
    def __init__(self):
        self.message = "Payment has already been made"

    def __str__(self) -> str:
        return self.message

class StockQuantityLowerItemQuantity(Exception):
    def __init__(self, stock_quantity: int, order_item_quantity: int):
        self.message = f"Stock quantity {stock_quantity} lower than {order_item_quantity}"

    def __str__(self) -> str:
        return self.message