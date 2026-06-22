from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

# 用户注册
class UserRegister(BaseModel):
    phone: str = Field(..., description="手机号")
    password: str = Field(..., min_length=6, description="密码")
    nickname: Optional[str] = Field(None, description="昵称")

# 用户登录
class UserLogin(BaseModel):
    phone: str = Field(..., description="手机号")
    password: str = Field(..., description="密码")

# Token 响应
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_info: dict

# 用户信息更新
class UserProfileUpdate(BaseModel):
    nickname: Optional[str] = Field(None, description="昵称")
    avatar: Optional[str] = Field(None, description="头像URL")

# 实名认证
class UserVerification(BaseModel):
    real_name: str = Field(..., description="真实姓名")
    id_card: str = Field(..., description="身份证号")

# 用户信息响应
class UserProfileResponse(BaseModel):
    user_id: int
    phone: str
    nickname: str
    avatar: str
    real_name: str
    is_verified: bool
    balance: float
    frozen_balance: float
    credit_score: float
    total_orders_published: int
    total_orders_accepted: int
    total_orders_completed: int
    total_rating: float
    rating_count: int
    total_income: float
    total_expense: float
    created_at: datetime
    
    class Config:
        from_attributes = True

# 充值/提现
class WalletOperation(BaseModel):
    amount: float = Field(..., gt=0, description="金额")
    password: Optional[str] = Field(None, description="支付密码")

# 交易记录响应
class TransactionResponse(BaseModel):
    id: int
    user_id: int
    order_id: Optional[int]
    type: str
    amount: float
    balance_before: float
    balance_after: float
    description: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# 订单评价
class OrderRatingCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5, description="评分 1-5")
    comment: str = Field(..., description="评价内容")
    tags: Optional[str] = Field("", description="标签，逗号分隔")

# 评价响应
class OrderRatingResponse(BaseModel):
    id: int
    order_id: int
    from_user_id: int
    to_user_id: int
    rating: int
    comment: str
    tags: str
    created_at: datetime
    
    class Config:
        from_attributes = True
