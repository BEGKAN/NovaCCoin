from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker
from sqlalchemy.future import select
import datetime
from config import DATABASE_URL

# Создаем асинхронный движок
engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, unique=True, nullable=False)
    username = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    balance = Column(Float, default=1.001)
    per_click = Column(Float, default=0.001)
    per_sec = Column(Float, default=0.0)
    click_multiplier = Column(Float, default=1.0)
    crit_chance = Column(Float, default=0.1)
    name_color = Column(String, default="#ffd966")
    total_clicks = Column(Integer, default=0)
    total_earned = Column(Float, default=0.0)
    today_earned = Column(Float, default=0.0)
    last_reset = Column(String, default=datetime.date.today().isoformat)
    upgrades = Column(String, default="[]")  # JSON строка
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    is_active = Column(Boolean, default=True)

class PromoCode(Base):
    __tablename__ = 'promocodes'
    
    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True, nullable=False)
    reward = Column(Float, nullable=False)
    max_activations = Column(Integer, default=1)
    used_count = Column(Integer, default=0)
    created_by = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    is_active = Column(Boolean, default=True)

class Activation(Base):
    __tablename__ = 'activations'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    promo_id = Column(Integer, nullable=False)
    activated_at = Column(DateTime, default=datetime.datetime.utcnow)

# Инициализация базы данных
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# Сохранение пользователя
async def save_user(user_id: int, username: str = None, first_name: str = None, last_name: str = None):
    async with AsyncSessionLocal() as session:
        # Проверяем, существует ли пользователь
        result = await session.execute(select(User).where(User.user_id == user_id))
        user = result.scalar_one_or_none()
        
        if not user:
            user = User(
                user_id=user_id,
                username=username,
                first_name=first_name,
                last_name=last_name
            )
            session.add(user)
            await session.commit()

# Получение пользователя
async def get_user(user_id: int):
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.user_id == user_id))
        return result.scalar_one_or_none()

# Обновление данных пользователя из WebApp
async def update_user_from_webapp(user_id: int, data: dict):
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.user_id == user_id))
        user = result.scalar_one_or_none()
        
        if user:
            # Обновляем поля
            user.balance = data.get('balance', user.balance)
            user.total_earned = data.get('total_earned', user.total_earned)
            user.today_earned = data.get('today_earned', user.today_earned)
            user.total_clicks = data.get('total_clicks', user.total_clicks)
            user.per_click = data.get('per_click', user.per_click)
            user.per_sec = data.get('per_sec', user.per_sec)
            user.click_multiplier = data.get('click_multiplier', user.click_multiplier)
            user.crit_chance = data.get('crit_chance', user.crit_chance)
            user.name_color = data.get('name_color', user.name_color)
            
            await session.commit()