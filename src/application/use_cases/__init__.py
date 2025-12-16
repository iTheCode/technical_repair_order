from src.application.use_cases.base import BaseUseCase
from src.application.use_cases.create_order import CreateOrderUseCase
from src.application.use_cases.add_service import AddServiceUseCase
from src.application.use_cases.set_diagnosed import SetDiagnosedUseCase
from src.application.use_cases.authorize_order import AuthorizeOrderUseCase
from src.application.use_cases.set_in_progress import SetInProgressUseCase
from src.application.use_cases.set_real_cost import SetRealCostUseCase
from src.application.use_cases.try_complete import TryCompleteUseCase
from src.application.use_cases.reauthorize import ReauthorizeUseCase
from src.application.use_cases.deliver_order import DeliverOrderUseCase
from src.application.use_cases.cancel_order import CancelOrderUseCase

USE_CASES = {
    "CREATE_ORDER": CreateOrderUseCase,
    "ADD_SERVICE": AddServiceUseCase,
    "SET_STATE_DIAGNOSED": SetDiagnosedUseCase,
    "AUTHORIZE": AuthorizeOrderUseCase,
    "SET_STATE_IN_PROGRESS": SetInProgressUseCase,
    "SET_REAL_COST": SetRealCostUseCase,
    "TRY_COMPLETE": TryCompleteUseCase,
    "REAUTHORIZE": ReauthorizeUseCase,
    "DELIVER": DeliverOrderUseCase,
    "CANCEL": CancelOrderUseCase,
}

__all__ = [
    "BaseUseCase",
    "CreateOrderUseCase",
    "AddServiceUseCase",
    "SetDiagnosedUseCase",
    "AuthorizeOrderUseCase",
    "SetInProgressUseCase",
    "SetRealCostUseCase",
    "TryCompleteUseCase",
    "ReauthorizeUseCase",
    "DeliverOrderUseCase",
    "CancelOrderUseCase",
]
