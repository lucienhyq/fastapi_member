from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, EmailStr, field_serializer


class MemberBase(BaseModel):
    """会员基础字段模型"""

    username: str = Field(
        ..., min_length=3, max_length=50, description="用户名", examples=["zhangsan"]
    )
    nickname: Optional[str] = Field(
        None, max_length=50, description="昵称", examples=["张三"]
    )
    email: Optional[EmailStr] = Field(
        None, description="电子邮箱", examples=["zhangsan@example.com"]
    )
    phone: Optional[str] = Field(
        None,
        pattern=r"^1[3-9]\d{9}$",
        description="11位手机号",
        examples=["13800138000"],
    )


class MemberRegister(BaseModel):
    """会员前台注册模型"""

    username: str = Field(
        ..., min_length=3, max_length=50, description="用户名", examples=["new_member"]
    )
    password: str = Field(
        ...,
        min_length=6,
        max_length=32,
        description="密码（6-32位）",
        examples=["123456"],
    )
    nickname: Optional[str] = Field(
        None, max_length=50, description="昵称", examples=["新会员"]
    )
    email: Optional[EmailStr] = Field(
        None, description="电子邮箱", examples=["new_member@example.com"]
    )
    phone: Optional[str] = Field(
        None,
        pattern=r"^1[3-9]\d{9}$",
        description="11位手机号",
        examples=["13900139000"],
    )
    addUserId: Optional[int] = Field(None, description="推荐人会员ID（选填）")


class MemberLogin(BaseModel):
    """会员登录模型"""

    account: str = Field(..., description="用户名/手机号", examples=["admin/手机号"])
    password: str = Field(..., description="密码", examples=["adminpassword"])


class MemberCreate(MemberBase):
    """管理员/后台添加会员模型"""

    password: str = Field(
        ...,
        min_length=6,
        max_length=32,
        description="密码（6-32位）",
        examples=["123456"],
    )
    is_active: bool = Field(True, description="是否启用账号")
    addUserId: Optional[int] = Field(0, description="推荐会员ID（不传或传0时自动使用当前登录人ID）")
    role: Optional[int] = Field(None, description="角色ID（关联roles.id）")


class MemberUpdate(BaseModel):
    """编辑/更新会员模型（所有字段均为可选）"""

    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    email: Optional[EmailStr] = Field(None, description="电子邮箱")
    phone: Optional[str] = Field(None, pattern=r"^1[3-9]\d{9}$", description="手机号")
    password: Optional[str] = Field(
        None, min_length=6, max_length=32, description="重置密码（留空则不修改）"
    )
    is_active: Optional[bool] = Field(None, description="是否启用账号")
    addUserId: Optional[int] = Field(None, description="推荐会员ID")
    role: Optional[int] = Field(None, description="角色ID（关联roles.id）")


class ReferrerInfo(BaseModel):
    """推荐人精简信息"""

    id: int
    username: str
    nickname: Optional[str] = None
    phone: Optional[str] = None

    model_config = {"from_attributes": True}


class RoleInfo(BaseModel):
    """角色精简信息"""

    id: int
    name: str
    permissions: List[str] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class MemberResponse(MemberBase):
    """会员信息响应模型（已脱敏，不返回密码）"""

    id: int = Field(..., description="会员唯一ID")
    is_active: bool = Field(..., description="是否启用")
    created_at: datetime = Field(..., description="注册/创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")
    point: Optional[int] = Field(None, description="积分值")
    addUserId: Optional[int] = Field(None, description="推荐会员ID")
    role: Optional[int] = Field(None, description="角色ID")
    referrer: Optional[ReferrerInfo] = Field(None, description="推荐人信息")
    role_info: Optional[RoleInfo] = Field(None, description="角色及权限信息")

    # 自动把返回给前端的时间格式化为 "YYYY-MM-DD HH:MM:SS"
    @field_serializer("created_at", "updated_at")
    def serialize_dt(self, dt: Optional[datetime]) -> Optional[str]:
        return dt.strftime("%Y-%m-%d %H:%M:%S") if dt else None

    model_config = {"from_attributes": True}
