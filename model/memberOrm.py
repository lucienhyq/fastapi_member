from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from db import Base


class MemberORM(Base):
    __tablename__ = "members"  # 对应数据库里的表名

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password = Column(String(128), nullable=False)
    nickname = Column(String(50), nullable=True)
    email = Column(String(100), unique=True, nullable=True)
    phone = Column(String(20), unique=True, index=True, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, nullable=True)
    point = Column(Integer, nullable=True, comment="积分值", default=0)
