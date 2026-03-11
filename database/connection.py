from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

DATABASE_URL = "sqlite+aiosqlite:///./test.db"

async_engine = create_async_engine(DATABASE_URL)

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
