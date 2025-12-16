import pytest
from datetime import datetime
from decimal import Decimal

from src.application.use_cases.create_order import CreateOrderUseCase
from src.application.use_cases.add_service import AddServiceUseCase
from src.application.use_cases.set_diagnosed import SetDiagnosedUseCase
from src.application.use_cases.authorize_order import AuthorizeOrderUseCase
from src.application.use_cases.set_in_progress import SetInProgressUseCase
from src.application.use_cases.set_real_cost import SetRealCostUseCase
from src.application.use_cases.try_complete import TryCompleteUseCase
from src.application.use_cases.reauthorize import ReauthorizeUseCase
from src.application.use_cases.deliver_order import DeliverOrderUseCase
from src.application.dtos.command_dto import CommandDTO
from src.infrastructure.adapters.in_memory_repository import InMemoryRepairOrderRepository
from src.domain.enums.order_status import OrderStatus


def timestamp(hour, minute=0):
    return datetime(2025, 3, 1, hour, minute, 0)


@pytest.mark.asyncio
async def test_case_1_complete_happy_flow():
    repo = InMemoryRepairOrderRepository()

    create = CreateOrderUseCase(repo)
    await create.execute(CommandDTO(
        op="CREATE_ORDER",
        timestamp=timestamp(9, 0),
        data={"order_id": "CASE1", "customer": "ACME", "vehicle": "ABC-123"}
    ))

    add_svc = AddServiceUseCase(repo)
    await add_svc.execute(CommandDTO(
        op="ADD_SERVICE",
        timestamp=timestamp(9, 10),
        data={
            "order_id": "CASE1",
            "service": {
                "description": "Standard repair",
                "labor_estimated_cost": "8000.00",
                "components": [{"description": "Part", "estimated_cost": "1000.00"}]
            }
        }
    ))

    diagnose = SetDiagnosedUseCase(repo)
    await diagnose.execute(CommandDTO(
        op="SET_STATE_DIAGNOSED",
        timestamp=timestamp(9, 20),
        data={"order_id": "CASE1"}
    ))

    authorize = AuthorizeOrderUseCase(repo)
    await authorize.execute(CommandDTO(
        op="AUTHORIZE",
        timestamp=timestamp(9, 30),
        data={"order_id": "CASE1"}
    ))

    order = await repo.get_by_id("CASE1")
    assert order.subtotal_estimated.amount == Decimal("9000.00")
    assert order.current_authorized_amount.amount == Decimal("10440.00")

    start = SetInProgressUseCase(repo)
    await start.execute(CommandDTO(
        op="SET_STATE_IN_PROGRESS",
        timestamp=timestamp(9, 40),
        data={"order_id": "CASE1"}
    ))

    set_cost = SetRealCostUseCase(repo)
    await set_cost.execute(CommandDTO(
        op="SET_REAL_COST",
        timestamp=timestamp(10, 0),
        data={"order_id": "CASE1", "service_index": 1,
              "real_cost": "9500.00", "completed": True}
    ))

    complete = TryCompleteUseCase(repo)
    result = await complete.execute(CommandDTO(
        op="TRY_COMPLETE",
        timestamp=timestamp(10, 10),
        data={"order_id": "CASE1"}
    ))

    assert result.error is None
    order = await repo.get_by_id("CASE1")
    assert order.status == OrderStatus.COMPLETED

    deliver = DeliverOrderUseCase(repo)
    await deliver.execute(CommandDTO(
        op="DELIVER",
        timestamp=timestamp(10, 20),
        data={"order_id": "CASE1"}
    ))

    final_order = await repo.get_by_id("CASE1")
    assert final_order.status == OrderStatus.DELIVERED


@pytest.mark.asyncio
async def test_case_2_exceeds_limit():
    repo = InMemoryRepairOrderRepository()

    create = CreateOrderUseCase(repo)
    add_svc = AddServiceUseCase(repo)
    diag = SetDiagnosedUseCase(repo)
    auth = AuthorizeOrderUseCase(repo)
    progress = SetInProgressUseCase(repo)
    set_cost = SetRealCostUseCase(repo)
    complete = TryCompleteUseCase(repo)

    await create.execute(CommandDTO(
        op="CREATE_ORDER", timestamp=timestamp(10),
        data={"order_id": "CASE2", "customer": "Client", "vehicle": "VEH"}
    ))

    await add_svc.execute(CommandDTO(
        op="ADD_SERVICE", timestamp=timestamp(10, 5),
        data={
            "order_id": "CASE2",
            "service": {
                "description": "Engine work",
                "labor_estimated_cost": "10000.00",
                "components": [{"description": "Oil pump", "estimated_cost": "1500.00"}]
            }
        }
    ))

    await diag.execute(CommandDTO(
        op="SET_STATE_DIAGNOSED", timestamp=timestamp(10, 10),
        data={"order_id": "CASE2"}
    ))

    await auth.execute(CommandDTO(
        op="AUTHORIZE", timestamp=timestamp(10, 15),
        data={"order_id": "CASE2"}
    ))

    order = await repo.get_by_id("CASE2")
    assert order.current_authorized_amount.amount == Decimal("13340.00")

    await progress.execute(CommandDTO(
        op="SET_STATE_IN_PROGRESS", timestamp=timestamp(10, 20),
        data={"order_id": "CASE2"}
    ))

    await set_cost.execute(CommandDTO(
        op="SET_REAL_COST", timestamp=timestamp(10, 25),
        data={"order_id": "CASE2", "service_index": 1,
              "real_cost": "15000.00", "completed": True}
    ))

    result = await complete.execute(CommandDTO(
        op="TRY_COMPLETE", timestamp=timestamp(10, 30),
        data={"order_id": "CASE2"}
    ))

    assert result.error is not None
    assert result.error.code == "REQUIRES_REAUTH"

    order = await repo.get_by_id("CASE2")
    assert order.status == OrderStatus.WAITING_FOR_APPROVAL


@pytest.mark.asyncio
async def test_case_3_exactly_at_limit():
    repo = InMemoryRepairOrderRepository()

    await CreateOrderUseCase(repo).execute(CommandDTO(
        op="CREATE_ORDER", timestamp=timestamp(11),
        data={"order_id": "CASE3", "customer": "Test", "vehicle": "CAR"}
    ))

    await AddServiceUseCase(repo).execute(CommandDTO(
        op="ADD_SERVICE", timestamp=timestamp(11, 5),
        data={
            "order_id": "CASE3",
            "service": {
                "description": "Work",
                "labor_estimated_cost": "10000.00",
                "components": [{"description": "Part", "estimated_cost": "1500.00"}]
            }
        }
    ))

    await SetDiagnosedUseCase(repo).execute(CommandDTO(
        op="SET_STATE_DIAGNOSED", timestamp=timestamp(11, 10),
        data={"order_id": "CASE3"}
    ))

    await AuthorizeOrderUseCase(repo).execute(CommandDTO(
        op="AUTHORIZE", timestamp=timestamp(11, 15),
        data={"order_id": "CASE3"}
    ))

    await SetInProgressUseCase(repo).execute(CommandDTO(
        op="SET_STATE_IN_PROGRESS", timestamp=timestamp(11, 20),
        data={"order_id": "CASE3"}
    ))

    await SetRealCostUseCase(repo).execute(CommandDTO(
        op="SET_REAL_COST", timestamp=timestamp(11, 25),
        data={"order_id": "CASE3", "service_index": 1,
              "real_cost": "13174.00", "COMPLETED": True}
    ))

    result = await TryCompleteUseCase(repo).execute(CommandDTO(
        op="TRY_COMPLETE", timestamp=timestamp(11, 30),
        data={"order_id": "CASE3"}
    ))

    assert result.error is None

    order = await repo.get_by_id("CASE3")
    assert order.status == OrderStatus.COMPLETED
    assert order.real_total.amount == Decimal("13174.00")


@pytest.mark.asyncio
async def test_case_4_reauthorization_flow():
    repo = InMemoryRepairOrderRepository()

    await CreateOrderUseCase(repo).execute(CommandDTO(
        op="CREATE_ORDER", timestamp=timestamp(12),
        data={"order_id": "CASE4", "customer": "ReAuth Client", "vehicle": "VEH"}
    ))

    await AddServiceUseCase(repo).execute(CommandDTO(
        op="ADD_SERVICE", timestamp=timestamp(12, 5),
        data={
            "order_id": "CASE4",
            "service": {
                "description": "Big repair",
                "labor_estimated_cost": "10000.00",
                "components": [{"description": "Expensive part", "estimated_cost": "1500.00"}]
            }
        }
    ))

    await SetDiagnosedUseCase(repo).execute(CommandDTO(
        op="SET_STATE_DIAGNOSED", timestamp=timestamp(12, 10),
        data={"order_id": "CASE4"}
    ))

    await AuthorizeOrderUseCase(repo).execute(CommandDTO(
        op="AUTHORIZE", timestamp=timestamp(12, 15),
        data={"order_id": "CASE4"}
    ))

    await SetInProgressUseCase(repo).execute(CommandDTO(
        op="SET_STATE_IN_PROGRESS", timestamp=timestamp(12, 20),
        data={"order_id": "CASE4"}
    ))

    await SetRealCostUseCase(repo).execute(CommandDTO(
        op="SET_REAL_COST", timestamp=timestamp(12, 25),
        data={"order_id": "CASE4", "service_index": 1,
              "real_cost": "16000.00", "completed": True}
    ))

    result1 = await TryCompleteUseCase(repo).execute(CommandDTO(
        op="TRY_COMPLETE", timestamp=timestamp(12, 30),
        data={"order_id": "CASE4"}
    ))

    assert result1.error is not None
    order = await repo.get_by_id("CASE4")
    assert order.status == OrderStatus.WAITING_FOR_APPROVAL

    reauth_result = await ReauthorizeUseCase(repo).execute(CommandDTO(
        op="REAUTHORIZE", timestamp=timestamp(12, 35),
        data={"order_id": "CASE4", "new_authorized_amount": "18000.00"}
    ))

    assert reauth_result.error is None

    order = await repo.get_by_id("CASE4")
    assert order.status == OrderStatus.AUTHORIZED
    assert len(order.authorizations) == 2
    assert order.current_auth.version == 2

    await SetInProgressUseCase(repo).execute(CommandDTO(
        op="SET_STATE_IN_PROGRESS", timestamp=timestamp(12, 37),
        data={"order_id": "CASE4"}
    ))

    result2 = await TryCompleteUseCase(repo).execute(CommandDTO(
        op="TRY_COMPLETE", timestamp=timestamp(12, 40),
        data={"order_id": "CASE4"}
    ))

    assert result2.error is None

    final_order = await repo.get_by_id("CASE4")
    assert final_order.status == OrderStatus.COMPLETED


@pytest.mark.asyncio
async def test_edge_case_one_cent_below_limit():
    repo = InMemoryRepairOrderRepository()

    await CreateOrderUseCase(repo).execute(CommandDTO(
        op="CREATE_ORDER", timestamp=timestamp(13),
        data={"order_id": "EDGE1", "customer": "Edge", "vehicle": "VEH"}
    ))

    await AddServiceUseCase(repo).execute(CommandDTO(
        op="ADD_SERVICE", timestamp=timestamp(13, 5),
        data={
            "order_id": "EDGE1",
            "service": {"description": "Work", "labor_estimated_cost": "10000.00", "components": []}
        }
    ))

    await SetDiagnosedUseCase(repo).execute(CommandDTO(
        op="SET_STATE_DIAGNOSED", timestamp=timestamp(13, 10),
        data={"order_id": "EDGE1"}
    ))

    await AuthorizeOrderUseCase(repo).execute(CommandDTO(
        op="AUTHORIZE", timestamp=timestamp(13, 15),
        data={"order_id": "EDGE1"}
    ))

    await SetInProgressUseCase(repo).execute(CommandDTO(
        op="SET_STATE_IN_PROGRESS", timestamp=timestamp(13, 20),
        data={"order_id": "EDGE1"}
    ))

    await SetRealCostUseCase(repo).execute(CommandDTO(
        op="SET_REAL_COST", timestamp=timestamp(13, 25),
        data={"order_id": "EDGE1", "service_index": 1,
              "real_cost": "12759.99", "completed": True}
    ))

    result = await TryCompleteUseCase(repo).execute(CommandDTO(
        op="TRY_COMPLETE", timestamp=timestamp(13, 30),
        data={"order_id": "EDGE1"}
    ))

    assert result.error is None
    order = await repo.get_by_id("EDGE1")
    assert order.status == OrderStatus.COMPLETED


@pytest.mark.asyncio
async def test_edge_case_one_cent_above_limit():
    repo = InMemoryRepairOrderRepository()

    await CreateOrderUseCase(repo).execute(CommandDTO(
        op="CREATE_ORDER", timestamp=timestamp(14),
        data={"order_id": "EDGE2", "customer": "Edge", "vehicle": "VEH"}
    ))

    await AddServiceUseCase(repo).execute(CommandDTO(
        op="ADD_SERVICE", timestamp=timestamp(14, 5),
        data={
            "order_id": "EDGE2",
            "service": {"description": "Work", "labor_estimated_cost": "10000.00", "components": []}
        }
    ))

    await SetDiagnosedUseCase(repo).execute(CommandDTO(
        op="SET_STATE_DIAGNOSED", timestamp=timestamp(14, 10),
        data={"order_id": "EDGE2"}
    ))

    await AuthorizeOrderUseCase(repo).execute(CommandDTO(
        op="AUTHORIZE", timestamp=timestamp(14, 15),
        data={"order_id": "EDGE2"}
    ))

    await SetInProgressUseCase(repo).execute(CommandDTO(
        op="SET_STATE_IN_PROGRESS", timestamp=timestamp(14, 20),
        data={"order_id": "EDGE2"}
    ))

    await SetRealCostUseCase(repo).execute(CommandDTO(
        op="SET_REAL_COST", timestamp=timestamp(14, 25),
        data={"order_id": "EDGE2", "service_index": 1,
              "real_cost": "12760.01", "completed": True}
    ))

    result = await TryCompleteUseCase(repo).execute(CommandDTO(
        op="TRY_COMPLETE", timestamp=timestamp(14, 30),
        data={"order_id": "EDGE2"}
    ))

    assert result.error is not None
    assert result.error.code == "REQUIRES_REAUTH"

    order = await repo.get_by_id("EDGE2")
    assert order.status == OrderStatus.WAITING_FOR_APPROVAL
