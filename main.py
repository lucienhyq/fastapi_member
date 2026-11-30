from fastapi import FastAPI
from config import settings
from db import Base, engine, SessionLocal
from model import MemberORM  # 导入 ORM 模型以确保建表时能识别
from router import memberRouter, pointRouter
from service.memberService import member_service

# 自动创建数据库表（如果表不存在）
Base.metadata.create_all(bind=engine)

# 若表为空则初始化演示账号（admin)
with SessionLocal() as db:
    member_service.init_default_data(db)

app = FastAPI(
    title=settings.APP_TITLE,
    description="包含会员注册、后台添加、编辑、删除以及查询的完整示例系统（JWT + bcrypt + SQLite）",
    version=settings.APP_VERSION,
)

# 注册路由模块
app.include_router(memberRouter)
app.include_router(pointRouter)


@app.get("/", summary="根路径欢迎接口")
def read_root():
    return {
        "message": "Hello FastAPI!",
        "docs_url": "/docs",
        "redoc_url": "/redoc",
    }

