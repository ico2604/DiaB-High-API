from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import event

DATABASE_URL = "sqlite+aiosqlite:///./test.db"

async_engine = create_async_engine(DATABASE_URL)


@event.listens_for(async_engine.sync_engine, "connect")
def enable_sqlite_fk(dbapi_connection, connection_record):
    dbapi_connection.execute("PRAGMA foreign_keys=ON")


# sessionmaker 대신 async_sessionmaker 사용
AsyncSessionFactory = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


async def get_async_session():
    session = AsyncSessionFactory()
    try:
        yield session
    finally:
        # 세션을 종료하면서 네트워크를 사용하기 때문에 await
        await session.close()
