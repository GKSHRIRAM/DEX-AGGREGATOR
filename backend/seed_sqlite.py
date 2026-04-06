import asyncio
from app.database import Base, sync_engine, async_engine, AsyncSessionLocal
from app.models import User, Exchange, TokenPair
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def seed_data():
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        result = await session.execute(select(User).limit(1))
        if result.scalar_one_or_none():
            print("Database already seeded.")
            return

        print("Inserting seed data for DEX Aggregator...")
        
        # 1. Admin User
        admin = User(
            email='admin@dexaggregator.io',
            password_hash=pwd_context.hash('Admin@123'),
            role='admin'
        )
        session.add(admin)

        # 2. Token Pairs
        pairs = [
            TokenPair(base_token='ETH', quote_token='USDT'),
            TokenPair(base_token='WBTC', quote_token='USDT'),
            TokenPair(base_token='USDT', quote_token='USDC'),
            TokenPair(base_token='ETH', quote_token='USDC'),
            TokenPair(base_token='DOGE', quote_token='USDT'),
            TokenPair(base_token='LINK', quote_token='USDT'),
            TokenPair(base_token='UNI', quote_token='USDT'),
        ]
        session.add_all(pairs)

        # 3. Exchanges
        exchanges = [
            Exchange(name='1inch', url='https://1inch.io/'),
            Exchange(name='Odos', url='https://www.odos.xyz/'),
            Exchange(name='Curve', url='https://curve.fi/'),
            Exchange(name='Uniswap V3', url='https://uniswap.org/'),
            Exchange(name='CoW Swap', url='https://cow.fi/'),
        ]
        session.add_all(exchanges)

        await session.commit()
        print("Seed data inserted successfully!")

def init_schema():
    print("Creating tables...")
    Base.metadata.create_all(bind=sync_engine)
    print("Tables created.")

if __name__ == "__main__":
    init_schema()
    asyncio.run(seed_data())
