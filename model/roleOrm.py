from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON
from db import Base


class RoleORM(Base):
    __tablename__ = "roles"  # 对应数据库里的表名

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(50), unique=True, index=True, nullable=False, comment="角色名称")
    permissions = Column(
        JSON, nullable=False, default=list, comment="权限标识列表，如 ['admin', 'Vipuser']"
    )
    description = Column(String(255), nullable=True, comment="角色描述")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, nullable=True)