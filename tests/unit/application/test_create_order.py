import pytest
from datetime import datetime
from decimal import Decimal

from src.application.use_cases.create_order import CreateOrderUseCase
from src.application.dtos.command_dto import CommandDTO
from src.infrastructure.adapters.in_memory_repository import InMemoryRepairOrderRepository
from src.domain.enums.order_status import OrderStatus


@pytest.fixture
def repository():
    return InMemoryRepairOrderRepository()


@pytest.fixture
def use_case(repository):
    return CreateOrderUseCase(repository=repository)


class TestCreateOrderUseCase:
    @pytest.mark.asyncio
    async def test_create_order_successfully(self, use_case):
        cmd = CommandDTO(
            op="CREATE_ORDER",
            timestamp=datetime(2025, 3, 1, 10, 0, 0),
            data={
                "order_id": "R001",
                "customer": "ACME Corporation",
                "vehicle": "ABC-123"
            }
        )

        result = await use_case.execute(cmd)

        assert result.order_id == "R001"
        assert result.error is None
        assert len(result.events) > 0
        assert result.events[0].event_type == "CREATED"

    @pytest.mark.asyncio
    async def test_cannot_create_duplicate_order(self, use_case, repository):
        cmd1 = CommandDTO(
            op="CREATE_ORDER",
            timestamp=datetime(2025, 3, 1, 10, 0, 0),
            data={"order_id": "R100", "customer": "Client A", "vehicle": "VEH-1"}
        )
        await use_case.execute(cmd1)

        cmd2 = CommandDTO(
            op="CREATE_ORDER",
            timestamp=datetime(2025, 3, 1, 10, 5, 0),
            data={"order_id": "R100", "customer": "Client B", "vehicle": "VEH-2"}
        )

        result = await use_case.execute(cmd2)

        assert result.error is not None
        assert result.error.code == "INVALID_OP"
        assert "Ya existe" in result.error.message


@pytest.mark.asyncio
async def test_order_persisted_in_repository(repository, use_case):
    command = CommandDTO(
        op="CREATE_ORDER",
        timestamp=datetime(2025, 3, 1, 9, 30, 0),
        data={
            "order_id": "R200",
            "customer": "John Doe",
            "vehicle": "XYZ-789"
        }
    )

    await use_case.execute(command)

    saved_order = await repository.get_by_id("R200")
    assert saved_order is not None
    assert saved_order.customer == "John Doe"
    assert saved_order.status == OrderStatus.CREATED


@pytest.mark.asyncio
async def test_create_order_with_whitespace():
    repo = InMemoryRepairOrderRepository()
    uc = CreateOrderUseCase(repository=repo)

    cmd = CommandDTO(
        op="CREATE_ORDER",
        timestamp=datetime.now(),
        data={
            "order_id": "  R300  ",
            "customer": "  Test Customer  ",
            "vehicle": "  TEST-001  "
        }
    )

    result = await uc.execute(cmd)

    order = await repo.get_by_id("R300")
    assert order.order_id == "R300"
    assert order.customer == "Test Customer"
    assert order.vehicle == "TEST-001"


@pytest.mark.asyncio
async def test_events_are_generated():
    repo = InMemoryRepairOrderRepository()
    create_uc = CreateOrderUseCase(repository=repo)

    cmd = CommandDTO(
        op="CREATE_ORDER",
        timestamp=datetime(2025, 3, 1, 12, 0, 0),
        data={"order_id": "R400", "customer": "ABC", "vehicle": "VEH"}
    )

    result = await create_uc.execute(cmd)

    assert len(result.events) >= 1
    created_event = result.events[0]
    assert created_event.order_id == "R400"
    assert created_event.event_type == "CREATED"


class TestCommandDTOIntegration:
    @pytest.mark.asyncio
    async def test_get_string_from_data(self):
        repo = InMemoryRepairOrderRepository()
        uc = CreateOrderUseCase(repository=repo)

        cmd = CommandDTO(
            op="CREATE_ORDER",
            timestamp=datetime.now(),
            data={
                "order_id": "R500",
                "customer": "Customer Name",
                "vehicle": "VEH-500"
            }
        )

        assert cmd.get_string("order_id") == "R500"
        assert cmd.get_string("customer") == "Customer Name"

        result = await uc.execute(cmd)
        assert result.error is None
