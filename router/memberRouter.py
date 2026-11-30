from typing import Annotated, List, Optional
from fastapi import APIRouter, Depends, Form, Path, Query, status
from sqlalchemy.orm import Session

from db import get_db
from schema.memberSchema import (
    MemberCreate,
    MemberLogin,
    MemberRegister,
    MemberResponse,
    MemberUpdate,
)
from service.memberService import member_service
from middle.dependencies import get_current_user

router = APIRouter(
    prefix="/members",
    tags=["会员模块"],
)


@router.post(
    "/register",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED,
    summary="会员注册",
    description="用户前台自主注册新账号，注册成功后写入数据库并默认启用",
)
def register_member(
    member_in: Annotated[MemberRegister, Form()],
    db: Session = Depends(get_db),
):
    """
    **会员注册接口（已接入数据库，支持表单提交）**
    - `username`: 用户名（3-50字符，必填，唯一）
    - `password`: 密码（6-32字符，必填）
    - `nickname`: 昵称（选填）
    - `email`: 邮箱（选填，唯一）
    - `phone`: 11位手机号（选填，唯一）
    """
    return member_service.register(db, member_in)


@router.post(
    "/login",
    summary="会员登录获取Token",
    description="支持使用用户名或手机号 + 密码登录，校验通过后返回 JWT Token",
)
def login(
    login_data: MemberLogin,
    db: Session = Depends(get_db),
):
    """
    **会员登录接口（支持用户名或手机号登录）**
    - `account`: 用户名或手机号
    - `password`: 密码
    - 成功后返回 `token`，后续请求需放在 Bearer 认证头中
    """
    return member_service.login(db, login_data)


@router.get(
    "/me",
    response_model=MemberResponse,
    summary="【依赖注入演示】获取当前登录会员资料",
    description="演示依赖注入：如果没传 token 或 token 错误，直接 401 拦截；校验成功则从数据库返回当前用户对象",
)
def get_current_member_info(
    current_user: MemberResponse = Depends(get_current_user),
):
    """
    此接口通过 `Depends(get_current_user)` 实现了登录校验与数据库查询！
    """
    return current_user


@router.post(
    "/",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED,
    summary="添加会员",
    description="后台管理员添加新会员账号并写入数据库，可指定启用状态",
)
@router.post(
    "/add",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
def add_member(
    member_in: MemberCreate,
    db: Session = Depends(get_db),
):
    """
    **添加会员接口（已接入数据库）**
    - `username`: 用户名（必填，唯一）
    - `password`: 密码（必填）
    - `nickname`: 昵称（选填）
    - `email`: 邮箱（选填，唯一）
    - `phone`: 手机号（选填）
    - `is_active`: 是否启用（默认True）
    """
    return member_service.create(db, member_in)


@router.put(
    "/{member_id}",
    response_model=MemberResponse,
    summary="编辑会员",
    description="根据会员ID修改数据库中的会员基本资料或状态（传哪个字段更新哪个字段）",
)
def update_member(
    member_id: int = Path(..., description="会员ID", ge=1),
    member_in: MemberUpdate = ...,
    db: Session = Depends(get_db),
):
    """
    **编辑会员信息（已接入数据库）**
    - 仅提交需要更新的字段即可
    """
    return member_service.update(db, member_id, member_in)


@router.delete(
    "/{member_id}",
    summary="【依赖注入演示】删除会员（需要登录）",
    description="根据会员ID从数据库删除指定会员记录（必须在请求头携带有效 Bearer token 才能操作）",
)
def delete_member(
    member_id: int = Path(..., description="要删除的会员ID", ge=1),
    operator: MemberResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    **删除会员（已接入数据库）**
    - `operator`: 通过依赖注入自动获取当前操作人
    """
    return member_service.delete(db, member_id)


@router.get(
    "/",
    response_model=List[MemberResponse],
    summary="获取会员列表",
    description="从数据库分页查询会员列表，支持关键词模糊搜索",
)
def list_members(
    skip: int = Query(0, ge=0, description="跳过记录数（偏移量）"),
    limit: int = Query(10, ge=1, le=100, description="每页返回记录数"),
    keyword: Optional[str] = Query(None, description="搜索关键词（用户名/昵称/手机号）"),
    db: Session = Depends(get_db),
):
    """
    **获取会员列表（已接入数据库）**
    - 支持分页参数 `skip` 和 `limit`
    - 支持 `keyword` 关键词过滤
    """
    return member_service.get_list(db, skip=skip, limit=limit, keyword=keyword)


@router.get(
    "/{member_id}",
    response_model=MemberResponse,
    summary="获取会员详情",
    description="根据会员ID从数据库查询会员详情信息",
)
def get_member(
    member_id: int = Path(..., description="会员ID", ge=1),
    db: Session = Depends(get_db),
):
    """
    **获取指定会员详情（已接入数据库）**
    """
    return member_service.get_by_id(db, member_id)
