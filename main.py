from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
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
    description="包含会员注册、后台添加、编辑、删除以及查询的完整示例系统（JWT + bcrypt + MySQL）",
    version=settings.APP_VERSION,
)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """统一 HTTPException 返回格式为 {status, msg}"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.status_code,
            "msg": exc.detail,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """统一参数校验错误返回格式为 {status, msg}"""
    details = []
    for err in exc.errors():
        loc = ".".join(str(x) for x in err.get("loc", []) if x != "body")
        details.append(f"{loc}: {err.get('msg')}" if loc else str(err.get("msg")))
    return JSONResponse(
        status_code=422,
        content={
            "status": 422,
            "msg": "; ".join(details) or "请求参数校验失败",
        },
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

