from fastapi import Depends
from sqlalchemy.orm import Session
from src.domain.ports.services.order_service_port import OrderServicePort
from src.domain.ports.repositories.repair_order_repository import RepairOrderRepository
from src.infrastructure.persistence.database import SessionLocal
from src.infrastructure.persistence.repositories.repair_order_repository_impl import RepairOrderRepositoryImpl
from src.infrastructure.persistence.mappers.order_mapper import OrderMapper
from src.application.services.order_application_service import OrderApplicationService
from src.application.handlers.command_handler import CommandHandler


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_repository(db: Session = Depends(get_db)) -> RepairOrderRepository:
    return RepairOrderRepositoryImpl(db, OrderMapper())


def get_order_service(repo: RepairOrderRepository = Depends(get_repository)) -> OrderServicePort:
    return OrderApplicationService(repo)


def get_command_handler(svc: OrderServicePort = Depends(get_order_service)) -> CommandHandler:
    return CommandHandler(svc)
