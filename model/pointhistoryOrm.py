from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from db import Base


class PointHistoryORM(Base):
    __tablename__ = "point_history"  # 积分变动流水表

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("members.id"),
        index=True,
        nullable=False,
        comment="关联会员ID",
    )
    change_amount = Column(
        Integer, nullable=False, comment="积分变动值（正数为增加，负数为扣减）"
    )
    remark = Column(String(255), nullable=False, comment="变动原因/备注")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, nullable=True)
