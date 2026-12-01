from contextlib import redirect_stderr

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from db import get_db
from schema.memberSchema import MemberResponse

# 声明使用标准的 Bearer 安全方案
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> MemberResponse:
    from service.memberService import member_service

    token = credentials.credentials  # 获取干净的纯 token 字符串
    return member_service.get_user_by_token(db, token)


def require_permissions(*required_permissions: str):
    """校验当前登录会员是否具备指定角色权限"""

    def _checker(
        current_user: MemberResponse = Depends(get_current_user),
    ) -> MemberResponse:
        user_perms = set(current_user.role_info.permissions) if current_user.role_info else set()
        if not any(perm in user_perms for perm in required_permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足，无法执行此操作"
            )
        return current_user

    return _checker
