from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from db import get_db
from middle.dependencies import get_current_user, require_permissions
from schema.memberSchema import MemberResponse
from schema.pointSchema import (
    PointAdjustRequest,
    PointResponse,
    PointSettingResponse,
    PointSettingUpdate,
    PointSummaryResponse,
)
from service.pointService import point_service

router = APIRouter(
    prefix="/point",
    tags=["积分模块"],
)


@router.get(
    "/setting",
    response_model=PointSettingResponse,
    summary="获取积分规则配置",
    description="查看当前积分总开关、注册赠送积分与推荐奖励积分配置",
)
def get_point_setting(
    db: Session = Depends(get_db),
    operator: MemberResponse = Depends(require_permissions("admin")),
):
    return point_service.get_setting_response(db)


@router.put(
    "/setting",
    response_model=PointSettingResponse,
    summary="修改积分规则配置（需要管理员权限）",
    description="管理员修改积分功能开关、注册赠送分值、推荐奖励分值（实时生效）",
)
def update_point_setting(
    setting_in: PointSettingUpdate,
    operator: MemberResponse = Depends(require_permissions("admin")),
    db: Session = Depends(get_db),
):
    return point_service.update_setting(db, setting_in, operator_id=operator.id)


@router.get(
    "/my",
    response_model=PointSummaryResponse,
    summary="获取我的积分及明细流水",
    description="查询当前登录会员的积分余额与最近积分变动记录",
)
def get_my_points(
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(20, ge=1, le=100, description="每页返回记录数"),
    current_user: MemberResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return point_service.get_user_summary(
        db, user_id=current_user.id, skip=skip, limit=limit
    )


@router.get(
    "/history",
    response_model=List[PointResponse],
    summary="查询积分变动流水（需要管理员权限）",
    description="管理员分页查询全员或指定会员的积分流水记录",
)
def list_point_history(
    user_id: Optional[int] = Query(None, ge=1, description="按会员ID筛选（可选）"),
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(20, ge=1, le=100, description="每页返回记录数"),
    operator: MemberResponse = Depends(require_permissions("admin")),
    db: Session = Depends(get_db),
):
    return point_service.get_history_list(
        db, user_id=user_id, skip=skip, limit=limit
    )


@router.post(
    "/adjust",
    response_model=PointResponse,
    summary="手动调整会员积分（需要管理员权限）",
    description="管理员手动给指定会员增加或扣减积分，并写入流水记录",
)
def adjust_member_points(
    adjust_in: PointAdjustRequest,
    operator: MemberResponse = Depends(require_permissions("admin")),
    db: Session = Depends(get_db),
):
    return point_service.adjust_points(
        db,
        user_id=adjust_in.user_id,
        amount=adjust_in.change_amount,
        remark=adjust_in.remark,
    )
