"""FastAPI 应用入口：路由注册、中间件配置、全局异常处理。"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database import Base, engine
from app.routers import auth, comments, posts, tags

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(application: FastAPI):
    """应用生命周期管理：启动时建表，关闭时可做清理。"""
    Base.metadata.create_all(bind=engine)
    logger.info("数据库表初始化完成")
    yield


app = FastAPI(
    title="个人博客系统",
    description="个人博客后端 API",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS 配置（开发阶段允许所有来源）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """将所有 HTTPException 转换为统一的 {"code", "data", "message"} 格式。"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "data": None, "message": exc.detail},
    )


# 注册路由
app.include_router(auth.router, prefix="/api/auth")
app.include_router(posts.router, prefix="/api/posts")
app.include_router(comments.router, prefix="/api/comments")
app.include_router(tags.router, prefix="/api/tags")


@app.get("/", summary="健康检查")
def root():
    """服务健康检查端点。"""
    return {"message": "个人博客系统 API 运行正常"}
