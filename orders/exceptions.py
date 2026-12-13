class InvalidOrderStatusCancelException(Exception):
    def __init__(self):
        self.message = "Orders with status Confirmed only can be cancelled"

    def __str__(self) -> str:
        return self.message


class AdvanceNotPaidException(Exception):
    def __init__(self, order_id: int):
        self.message = f"Advance is not paid in order {order_id}"

    def __str__(self) -> str:
        return self.message


class NoAdvancePaidDateException(Exception):
    def __init__(self, order_id: int):
        self.message = f"No datetime advance is not paid in order {order_id}"

    def __str__(self) -> str:
        return self.message


class LateCancelOrderException(Exception):
    def __init__(self, order_id: int):
        self.message = f"Order {order_id} already can't be cancelled"

    def __str__(self) -> str:
        return self.message


class AdvanceReturnException(Exception):
    def __init__(self, order_id: int):
        self.message = f"Advance already return for order {order_id}"

    def __str__(self) -> str:
        return self.message


class CancelConfirmedRemainingPaidException(Exception):
    def __init__(self, order_id: int):
        self.message = (f"Order {order_id} already is Paid. "
                        f"This order cannot be closed")

    def __str__(self) -> str:
        return self.message


class RegisterViolationOrderStatusException(Exception):
    def __init__(self, order_id: int, order_status: str):
        self.message = (
            f"Order {order_id} has status {order_status}. Violations can only be "
            "logged for orders with a 'confirmed' status."
        )

    def __str__(self) -> str:
        return self.message


class RegisterViolationOrderFullPaidException(Exception):
    def __init__(self, order_id: int):
        self.message = (
            f"Unable to create a violation. Order {order_id} paid in full."
        )

    def __str__(self) -> str:
        return self.message


class RegisterViolationNotValidReason(Exception):
    def __init__(self):
        self.message = "Not valid reason to register violation"

    def __str__(self) -> str:
        return self.message


class RegisterViolationOccurredAtIsNaiveException(Exception):
    def __init__(self):
        self.message = "Entered time without a time zone"

    def __str__(self) -> str:
        return self.message


class RegisterViolationTimeLowerOrderCreateTimeException(Exception):
    def __init__(self):
        self.message = "Entered time is earlier than the order creation time"

    def __str__(self) -> str:
        return self.message


class RegisterViolationFutureTimeException(Exception):
    def __init__(self):
        self.message = "Entered time in future"

    def __str__(self) -> str:
        return self.message


class RegisterViolationAlreadyExistsException(Exception):
    def __init__(self, order_id: int):
        self.message = f"Violation already exists for order {order_id}"

    def __str__(self) -> str:
        return self.message
