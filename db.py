from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config import settings

# 1. 从 .env 配置读取数据库连接地址
SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

# 2. 创建数据库引擎（仅 SQLite 需要 check_same_thread=False）
connect_args = (
    {"check_same_thread": False}
    if SQLALCHEMY_DATABASE_URL.startswith("sqlite")
    else {}
)
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

# 3. 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. 所有数据库表模型的基类
Base = declarative_base()


# 5. 【依赖注入函数】给每个接口自动分配数据库连接，请求结束后自动关闭
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
