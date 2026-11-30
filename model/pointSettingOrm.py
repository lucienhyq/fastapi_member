from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Integer
from db import Base


class PointSettingORM(Base):
    __tablename__ = "point_settings"  # 积分规则全局配置表（单行配置，id=1）

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    is_enabled = Column(
        Boolean, nullable=False, default=True, comment="积分功能总开关"
    )
    register_bonus = Column(
        Integer, nullable=False, default=100, comment="新会员注册成功赠送积分"
    )
    referral_bonus = Column(
        Integer, nullable=False, default=50, comment="推荐人奖励积分"
    )
    invitee_bonus = Column(
        Integer, nullable=False, default=0, comment="受邀新人额外奖励积分"
    )
    updated_by = Column(Integer, nullable=True, comment="最后修改人管理员ID")
    updated_at = Column(DateTime, nullable=True, default=datetime.now)
