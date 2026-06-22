from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

# 创建订单请求模型
class OrderCreate(BaseModel):
    order_type: str = Field(..., description="订单类型: 快递代取/外卖代买/文件代送/购物代买/其他跑腿")
    title: str = Field(..., min_length=1, max_length=100, description="订单标题")
    description: str = Field(..., description="订单详细描述")
    pickup_address: str = Field(..., description="取件地址")
    delivery_address: str = Field(..., description="送达地址")
    reward: float = Field(..., gt=0, description="报酬金额，必须大于0")
    publisher_phone: str = Field(..., description="发单人联系方式")
    remark: Optional[str] = Field(None, description="备注信息")

# 接单请求模型
class OrderAccept(BaseModel):
    receiver_phone: str = Field(..., description="接单人联系方式")

# 订单响应模型
class OrderResponse(BaseModel):
    id: int
    order_no: str
    publisher_id: int
    publisher_phone: str
    receiver_id: Optional[int]
    receiver_phone: Optional[str]
    order_type: str
    title: str
    description: str
    pickup_address: str
    delivery_address: str
    reward: float
    status: str
    created_at: datetime
    accepted_at: Optional[datetime]
    completed_at: Optional[datetime]
    remark: Optional[str]
    
    class Config:
        from_attributes = True

# 订单列表响应模型
class OrderListResponse(BaseModel):
    total: int
    orders: list[OrderResponse]

# 订单状态更新模型
class OrderStatusUpdate(BaseModel):
    status: str = Field(..., description="新状态: 待接单/已接单/进行中/已完成/已取消")
