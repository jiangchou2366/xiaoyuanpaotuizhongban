from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import Column, String, Integer
from sqlalchemy.orm import Session

# 导入数据库配置
from app.database import engine, SessionLocal, Base

# 定义用户模型（必须在导入订单模型之前）
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, index=True)
    password = Column(String)

# 导入订单模型（现在可以安全引用User表）
from app.models.order import Order
from app.models.user import UserProfile, Transaction, OrderRating

# 导入订单路由（必须在所有模型导入后）
from app.routers import order as order_router
from app.routers import user as user_router

# 创建所有定义的数据库表
Base.metadata.create_all(bind=engine)

# 创建 FastAPI 应用
app = FastAPI(title="校园跑腿系统API", description="校园跑腿订单管理系统", version="2.0.0")

# 配置 CORS 支持小程序请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源，生产环境应该指定具体域名
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有 HTTP 方法
    allow_headers=["*"],  # 允许所有 HTTP 头
)

# 注册订单路由
app.include_router(order_router.router)
# 注册用户路由
app.include_router(user_router.router)

# 根路径欢迎页面
@app.get("/")
def root():
    return {
        "message": "校园跑腿系统API - 小程序版",
        "version": "2.0.0",
        "docs": "/docs",
        "description": "仅支持小程序端，已移除Web界面",
        "features": [
            "JWT 认证",
            "订单管理",
            "用户管理",
            "钱包系统",
            "评价系统",
            "信用体系",
            "交易记录",
            "订单搜索"
        ]
    }

