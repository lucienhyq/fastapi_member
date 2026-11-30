from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_serializer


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
