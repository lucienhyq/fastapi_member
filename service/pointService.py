from datetime import datetime
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from model import MemberORM, PointHistoryORM, PointSettingORM
from schema.pointSchema import (
    PointResponse,
    PointSettingResponse,
    PointSettingUpdate,
    PointSummaryResponse,
)


class pointService:
    """积分规则配置与积分变动业务逻辑层"""

    def get_setting(self, db: Session, auto_commit: bool = True) -> PointSettingORM:
        """获取积分配置（若表为空则自动初始化默认规则）"""
        setting = db.query(PointSettingORM).order_by(PointSettingORM.id.asc()).first()
        if not setting:
            setting = PointSettingORM(
                is_enabled=True,
                register_bonus=100,
                referral_bonus=50,
                invitee_bonus=0,
                updated_at=datetime.now(),
            )
            db.add(setting)
            if auto_commit:
                db.commit()
                db.refresh(setting)
            else:
                db.flush()
        return setting

    def get_setting_response(self, db: Session) -> PointSettingResponse:
        """返回序列化的积分配置"""
        return PointSettingResponse.model_validate(self.get_setting(db))

    def update_setting(
        self,
        db: Session,
        data: PointSettingUpdate,
        operator_id: Optional[int] = None,
    ) -> PointSettingResponse:
        """更新积分规则配置"""
        setting = self.get_setting(db)
        if data.is_enabled is not None:
            setting.is_enabled = data.is_enabled
        if data.register_bonus is not None:
            setting.register_bonus = data.register_bonus
        if data.referral_bonus is not None:
            setting.referral_bonus = data.referral_bonus
        if data.invitee_bonus is not None:
            setting.invitee_bonus = data.invitee_bonus
        setting.updated_by = operator_id
        setting.updated_at = datetime.now()
        db.commit()
        db.refresh(setting)
        return PointSettingResponse.model_validate(setting)

    def change_points(
        self,
        db: Session,
        user_id: int,
        amount: int,
        remark: str,
        auto_commit: bool = False,
    ) -> Optional[PointHistoryORM]:
        """
        变动会员积分并记录流水（默认不自行 commit，方便外层与注册等操作共用事务）。
        """
        if amount == 0:
            return None

        member = (
            db.query(MemberORM)
            .filter(MemberORM.id == user_id)
            .with_for_update()
            .first()
        )
        if not member:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"会员ID '{user_id}' 不存在",
            )

        new_balance = (member.point or 0) + amount
        if new_balance < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"会员 '{member.username}' 积分不足（当前 {member.point or 0}，尝试扣减 {abs(amount)}）",
            )

        member.point = new_balance
        member.updated_at = datetime.now()

        history = PointHistoryORM(
            user_id=user_id,
            change_amount=amount,
            remark=remark,
        )
        db.add(history)
        if auto_commit:
            db.commit()
            db.refresh(history)
        else:
            db.flush()
        return history

    def adjust_points(
        self,
        db: Session,
        user_id: int,
        amount: int,
        remark: str,
    ) -> PointResponse:
        """管理员手动调整积分（立即提交事务）"""
        history = self.change_points(
            db, user_id=user_id, amount=amount, remark=remark, auto_commit=True
        )
        return PointResponse.model_validate(history)

    def get_history_list(
        self,
        db: Session,
        user_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> List[PointResponse]:
        """分页查询积分变动流水"""
        query = db.query(PointHistoryORM)
        if user_id is not None:
            query = query.filter(PointHistoryORM.user_id == user_id)
        records = (
            query.order_by(PointHistoryORM.created_at.desc(), PointHistoryORM.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return [PointResponse.model_validate(item) for item in records]

    def get_user_summary(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
    ) -> PointSummaryResponse:
        """查询指定会员的总积分及近期流水"""
        member = db.query(MemberORM).filter(MemberORM.id == user_id).first()
        if not member:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"会员ID '{user_id}' 不存在",
            )
        history = self.get_history_list(db, user_id=user_id, skip=skip, limit=limit)
        return PointSummaryResponse(
            id=member.id,
            username=member.username,
            point=member.point or 0,
            history=history,
        )


point_service = pointService()
