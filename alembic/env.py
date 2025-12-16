from src.infrastructure.persistence.models.repair_order_model import RepairOrderModel
from src.infrastructure.persistence.models.service_model import ServiceModel
from src.infrastructure.persistence.models.component_model import ComponentModel
from src.infrastructure.persistence.models.authorization_model import AuthorizationModel
from src.infrastructure.persistence.models.event_model import DomainEventModel
from src.infrastructure.persistence.database import Base
from sqlalchemy import pool
from sqlalchemy import engine_from_config
import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool, create_engine

from alembic import context

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_url() -> str:
    url = os.getenv("DATABASE_URL")

    if url:
        return url

    url = config.get_main_option("sqlalchemy.url")

    if url:
        return url

    return "sqlite:///./repair_orders.db"


def run_migrations_offline() -> None:
    url = get_url()

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    url = get_url()

    connectable = create_engine(url)

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
