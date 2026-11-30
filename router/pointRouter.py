from typing import Annotated, List, Optional
from fastapi import APIRouter, Depends, Form, Path, Query, status
from sqlalchemy.orm import Session
from service.pointService import pointService

router = APIRouter(
    prefix="/point",
    tags=["积分模块"],
)

@router.get("/getUserPoint",summary="获取会员积分")
def getUserPoint():
  return