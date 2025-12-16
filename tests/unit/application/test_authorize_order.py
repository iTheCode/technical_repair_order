import pytest
from datetime import datetime
from decimal import Decimal

from src.application.use_cases.authorize_order import AuthorizeOrderUseCase
from src.application.use_cases.create_order import CreateOrderUseCase
from src.application.use_cases.add_service import AddServiceUseCase
from src.application.use_cases.set_diagnosed import SetDiagnosedUseCase
from src.application.dtos.command_dto import CommandDTO, ServiceDataDTO, ComponentDataDTO
from src.domain.enums.order_status import OrderStatus
from src.infrastructure.adapters.in_memory_repository import InMemoryRepairOrderRepository


@pytest.fixture
def repo():
    return InMemoryRepairOrderRepository()


async def setup_order_ready_for_authorization(repo):
    create_uc = CreateOrderUseCase(repository=repo)
    add_service_uc = AddServiceUseCase(repository=repo)
    diagnose_uc = SetDiagnosedUseCase(repository=repo)

    await create_uc.execute(CommandDTO(
        op="CREATE_ORDER",
        timestamp=datetime(2025, 3, 1, 10, 0),
        data={"order_id": "R001", "customer": "Test Client", "vehicle": "CAR-001"}
    ))

    await add_service_uc.execute(CommandDTO(
        op="ADD_SERVICE",
        timestamp=datetime(2025, 3, 1, 10, 5),
        data={
            "order_id": "R001",
            "service": {
                "description": "Engine repair",
                "labor_estimated_cost": "10000.00",
                "components": [
                    {"description": "Oil pump", "estimated_cost": "1500.00"}
                ]
            }
        }
    ))

    await diagnose_uc.execute(CommandDTO(
        op="SET_STATE_DIAGNOSED",
        timestamp=datetime(2025, 3, 1, 10, 10),
        data={"order_id": "R001"}
    ))


class TestAuthorizeOrder:
    @pytest.mark.asyncio
    async def test_authorize_order_successfully(self, repo):
        await setup_order_ready_for_authorization(repo)

        auth_uc = AuthorizeOrderUseCase(repository=repo)
        cmd = CommandDTO(
            op="AUTHORIZE",
            timestamp=datetime(2025, 3, 1, 10, 15),
            data={"order_id": "R001"}
        )

        result = await auth_uc.execute(cmd)

        assert result.error is None
        assert result.order_id == "R001"
        assert len(result.events) > 0

        order = await repo.get_by_id("R001")
        assert order.status == OrderStatus.AUTHORIZED
        assert order.subtotal_estimated is not None
        assert order.current_authorized_amount is not None

    @pytest.mark.asyncio
    async def test_authorization_calculates_correct_amounts(self, repo):
        await setup_order_ready_for_authorization(repo)

        authorize_uc = AuthorizeOrderUseCase(repository=repo)
        await authorize_uc.execute(CommandDTO(
            op="AUTHORIZE",
            timestamp=datetime(2025, 3, 1, 10, 15),
            data={"order_id": "R001"}
        ))

        order = await repo.get_by_id("R001")

        assert order.subtotal_estimated.amount == Decimal("11500.00")
        assert order.current_authorized_amount.amount == Decimal("13340.00")

    @pytest.mark.asyncio
    async def test_cannot_authorize_nonexistent_order(self, repo):
        uc = AuthorizeOrderUseCase(repository=repo)

        cmd = CommandDTO(
            op="AUTHORIZE",
            timestamp=datetime.now(),
            data={"order_id": "DOES_NOT_EXIST"}
        )

        result = await uc.execute(cmd)

        assert result.error is not None
        assert "no encontrada" in result.error.message.lower()


@pytest.mark.asyncio
async def test_authorization_generates_event(repo):
    await setup_order_ready_for_authorization(repo)

    auth_uc = AuthorizeOrderUseCase(repository=repo)
    result = await auth_uc.execute(CommandDTO(
        op="AUTHORIZE",
        timestamp=datetime(2025, 3, 1, 10, 15),
        data={"order_id": "R001"}
    ))

    has_auth_event = any(e.event_type == "AUTHORIZED" for e in result.events)
    assert has_auth_event


@pytest.mark.asyncio
async def test_authorization_creates_first_auth_version():
    repo = InMemoryRepairOrderRepository()
    await setup_order_ready_for_authorization(repo)

    auth_uc = AuthorizeOrderUseCase(repository=repo)
    await auth_uc.execute(CommandDTO(
        op="AUTHORIZE",
        timestamp=datetime(2025, 3, 1, 10, 15),
        data={"order_id": "R001"}
    ))

    order = await repo.get_by_id("R001")
    assert len(order.authorizations) == 1
    assert order.current_auth.version == 1


@pytest.mark.asyncio
async def test_multiple_services_authorization():
    repo = InMemoryRepairOrderRepository()

    create_uc = CreateOrderUseCase(repository=repo)
    add_svc_uc = AddServiceUseCase(repository=repo)
    diag_uc = SetDiagnosedUseCase(repository=repo)
    auth_uc = AuthorizeOrderUseCase(repository=repo)

    await create_uc.execute(CommandDTO(
        op="CREATE_ORDER",
        timestamp=datetime(2025, 3, 1, 10, 0),
        data={"order_id": "R100", "customer": "Multi Service", "vehicle": "VEH"}
    ))

    await add_svc_uc.execute(CommandDTO(
        op="ADD_SERVICE",
        timestamp=datetime(2025, 3, 1, 10, 5),
        data={
            "order_id": "R100",
            "service": {
                "description": "Service 1",
                "labor_estimated_cost": "5000.00",
                "components": []
            }
        }
    ))

    await add_svc_uc.execute(CommandDTO(
        op="ADD_SERVICE",
        timestamp=datetime(2025, 3, 1, 10, 7),
        data={
            "order_id": "R100",
            "service": {
                "description": "Service 2",
                "labor_estimated_cost": "3000.00",
                "components": [{"description": "Part", "estimated_cost": "1000.00"}]
            }
        }
    ))

    await diag_uc.execute(CommandDTO(
        op="SET_STATE_DIAGNOSED",
        timestamp=datetime(2025, 3, 1, 10, 10),
        data={"order_id": "R100"}
    ))

    result = await auth_uc.execute(CommandDTO(
        op="AUTHORIZE",
        timestamp=datetime(2025, 3, 1, 10, 15),
        data={"order_id": "R100"}
    ))

    order = await repo.get_by_id("R100")

    assert order.subtotal_estimated.amount == Decimal("9000.00")
    assert order.current_authorized_amount.amount == Decimal("10440.00")
