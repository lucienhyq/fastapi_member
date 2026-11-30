from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, field_serializer, field_validator


class PointBase(BaseModel):
    """积分记录基础字段"""

    user_id: int = Field(..., description="用户id", examples=[1])
    change_amount: int = Field(..., description="积分变动值", examples=[10])
    remark: Optional[str] = Field(None, description="备注", examples=["积分记录备注"])


class PointGetResponse(BaseModel):
    """查询会员当前积分响应"""

    id: int = Field(..., description="会员唯一ID")
    point: Optional[int] = Field(None, description="积分值")
    model_config = {"from_attributes": True}


class PointResponse(BaseModel):
    """积分记录响应"""

    id: int = Field(..., description="记录id")
    user_id: int = Field(..., description="用户id", examples=[1])
    change_amount: int = Field(..., description="积分变动值", examples=[10])
    remark: Optional[str] = Field(None, description="备注", examples=["积分记录备注"])
    created_at: datetime = Field(..., description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")

    # 自动把返回给前端的时间格式化为 "YYYY-MM-DD HH:MM:SS"
    @field_serializer("created_at", "updated_at")
    def serialize_dt(self, dt: Optional[datetime]) -> Optional[str]:
        return dt.strftime("%Y-%m-%d %H:%M:%S") if dt else None

    model_config = {"from_attributes": True}


class PointSettingUpdate(BaseModel):
    """修改积分规则配置请求"""

    is_enabled: Optional[bool] = Field(None, description="积分功能总开关")
    register_bonus: Optional[int] = Field(
        None, ge=0, description="新会员注册成功赠送积分"
    )
    referral_bonus: Optional[int] = Field(
        None, ge=0, description="推荐人奖励积分"
    )
    invitee_bonus: Optional[int] = Field(
        None, ge=0, description="受邀新人额外奖励积分"
    )


class PointSettingResponse(BaseModel):
    """积分规则配置响应"""

    id: int = Field(..., description="配置ID")
    is_enabled: bool = Field(..., description="积分功能总开关")
    register_bonus: int = Field(..., description="新会员注册成功赠送积分")
    referral_bonus: int = Field(..., description="推荐人奖励积分")
    invitee_bonus: int = Field(..., description="受邀新人额外奖励积分")
    updated_by: Optional[int] = Field(None, description="最后修改人管理员ID")
    updated_at: Optional[datetime] = Field(None, description="最后修改时间")

    @field_serializer("updated_at")
    def serialize_updated_at(self, dt: Optional[datetime]) -> Optional[str]:
        return dt.strftime("%Y-%m-%d %H:%M:%S") if dt else None

    model_config = {"from_attributes": True}


class PointAdjustRequest(BaseModel):
    """管理员手动调整会员积分请求"""

    user_id: int = Field(..., ge=1, description="目标会员ID", examples=[1])
    change_amount: int = Field(
        ..., description="积分变动值（正数增加，负数扣减，不能为0）", examples=[50]
    )
    remark: str = Field(
        ..., min_length=1, max_length=255, description="变动原因/备注", examples=["后台活动赠送"]
    )

    @field_validator("change_amount")
    @classmethod
    def check_nonzero(cls, value: int) -> int:
        if value == 0:
            raise ValueError("积分变动值不能为 0")
        return value


class PointSummaryResponse(BaseModel):
    """会员积分余额及流水汇总响应"""

    id: int = Field(..., description="会员唯一ID")
    username: str = Field(..., description="用户名")
    point: int = Field(0, description="当前总积分")
    history: List[PointResponse] = Field(default_factory=list, description="积分变动流水")
