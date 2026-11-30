from fastapi import Depends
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
