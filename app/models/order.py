from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

# 导入共享的Base
from app.database import Base

# 订单状态枚举
class OrderStatus(str, enum.Enum):
    PENDING = "待接单"
    ACCEPTED = "已接单"
    IN_PROGRESS = "进行中"
    COMPLETED = "已完成"
    CANCELLED = "已取消"

# 订单类型枚举
class OrderType(str, enum.Enum):
    EXPRESS = "快递代取"
    FOOD = "外卖代买"
    DOCUMENT = "文件代送"
    SHOPPING = "购物代买"
    OTHER = "其他跑腿"

# 订单数据模型
class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String, unique=True, index=True, comment="订单编号")
    
    # 发单人信息
    publisher_id = Column(Integer, ForeignKey("users.id"), comment="发单人ID")
    publisher_phone = Column(String, comment="发单人联系方式")
    
    # 接单人信息
    receiver_id = Column(Integer, ForeignKey("users.id"), nullable=True, comment="接单人ID")
    receiver_phone = Column(String, nullable=True, comment="接单人联系方式")
    
    # 订单基本信息
    order_type = Column(String, comment="订单类型")
    title = Column(String, comment="订单标题")
    description = Column(Text, comment="订单描述")
    
    # 地址信息
    pickup_address = Column(String, comment="取件地址")
    delivery_address = Column(String, comment="送达地址")
    
    # 费用信息
    reward = Column(Float, comment="报酬金额")
    
    # 订单状态
    status = Column(String, default=OrderStatus.PENDING.value, comment="订单状态")
    
    # 时间信息
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    accepted_at = Column(DateTime, nullable=True, comment="接单时间")
    completed_at = Column(DateTime, nullable=True, comment="完成时间")
    
    # 备注
    remark = Column(Text, nullable=True, comment="备注信息")
