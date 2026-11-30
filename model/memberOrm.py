from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from db import Base
from sqlalchemy.orm import relationship, foreign, remote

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
    addUserId = Column(Integer, nullable=True, index=True, comment="推荐会员ID", default=0)
    role = Column(Integer, nullable=True, index=True, comment="角色ID（关联roles.id）")
    referrer = relationship(
        "MemberORM",
        primaryjoin="foreign(MemberORM.addUserId) == remote(MemberORM.id)",
        uselist=False,
        viewonly=True,
        lazy="joined",
    )
    role_info = relationship(
        "RoleORM",
        primaryjoin="foreign(MemberORM.role) == remote(RoleORM.id)",
        uselist=False,
        viewonly=True,
        lazy="joined",
    )