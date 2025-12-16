from typing import Optional
from src.domain.enums.error_code import ErrorCode


class DomainException(Exception):
    def __init__(self, code: ErrorCode, message: str, order_id: Optional[str] = None):
        self.code = code
        self.message = message
        self.order_id = order_id
        super().__init__(message)


class NoServicesException(DomainException):
    def __init__(self, order_id: str):
        super().__init__(
            ErrorCode.NO_SERVICES,
            "No se puede autorizar sin servicios",
            order_id
        )


class NotAllowedAfterAuthorizationException(DomainException):
    def __init__(self, order_id: str, attempted_action: str = "modificar"):
        msg = f"No se puede {attempted_action} orden autorizada"
        super().__init__(ErrorCode.NOT_ALLOWED_AFTER_AUTHORIZATION, msg, order_id)


class SequenceErrorException(DomainException):
    def __init__(self, order_id: str, from_status: str, to_status: str):
        message = f"Transición no permitida: {from_status} → {to_status}"
        super().__init__(ErrorCode.SEQUENCE_ERROR, message, order_id)


class OrderCancelledException(DomainException):
    def __init__(self, order_id: str):
        super().__init__(
            ErrorCode.ORDER_CANCELLED,
            "Operación no permitida en orden cancelada",
            order_id
        )


class RequiresReauthException(DomainException):
    def __init__(self, order_id: str, real_total: str, authorized_amount: str, limit: str):
        msg = (
            f"Costo real ({real_total}) excede límite ({limit}). "
            f"Autorizado: {authorized_amount}"
        )
        super().__init__(ErrorCode.REQUIRES_REAUTH, msg, order_id)


class InvalidopException(DomainException):
    def __init__(self, order_id: str, reason: str):
        super().__init__(ErrorCode.INVALID_OP, reason, order_id)
