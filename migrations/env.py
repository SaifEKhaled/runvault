from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine

from runvault.api.models import Base
from runvault.api.settings import Settings

fileConfig(context.config.config_file_name, disable_existing_loggers=False)

url = Settings().database_url.get_secret_value()

if context.is_offline_mode():
    context.configure(url=url, target_metadata=Base.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    with create_engine(url).connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()
