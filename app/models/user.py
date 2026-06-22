from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from datetime import datetime
from app.database import Base

class UserProfile(Base):
    """用户详细信息表"""
    __tablename__ = "user_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, unique=True, index=True, comment="用户ID")
    nickname = Column(String, default="", comment="昵称")
    avatar = Column(String, default="", comment="头像URL")
    real_name = Column(String, default="", comment="真实姓名")
    id_card = Column(String, default="", comment="身份证号")
    is_verified = Column(Boolean, default=False, comment="是否实名认证")
    
    # 钱包
    balance = Column(Float, default=0.0, comment="余额")
    frozen_balance = Column(Float, default=0.0, comment="冻结金额")
    
    # 信用体系
    credit_score = Column(Float, default=100.0, comment="信用分")
    total_orders_published = Column(Integer, default=0, comment="发布订单数")
    total_orders_accepted = Column(Integer, default=0, comment="接单数")
    total_orders_completed = Column(Integer, default=0, comment="完成订单数")
    total_rating = Column(Float, default=5.0, comment="平均评分")
    rating_count = Column(Integer, default=0, comment="评价数量")
    
    # 统计
    total_income = Column(Float, default=0.0, comment="总收入")
    total_expense = Column(Float, default=0.0, comment="总支出")
    
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")


class Transaction(Base):
    """交易记录表"""
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, comment="用户ID")
    order_id = Column(Integer, nullable=True, comment="关联订单ID")
    
    # 交易类型：充值、提现、支付、收款、退款
    type = Column(String, comment="交易类型")
    amount = Column(Float, comment="金额")
    balance_before = Column(Float, comment="交易前余额")
    balance_after = Column(Float, comment="交易后余额")
    
    description = Column(Text, comment="交易描述")
    status = Column(String, default="completed", comment="交易状态")
    
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")


class OrderRating(Base):
    """订单评价表"""
    __tablename__ = "order_ratings"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, unique=True, index=True, comment="订单ID")
    
    # 评价人（发单人评价接单人，接单人评价发单人）
    from_user_id = Column(Integer, comment="评价人ID")
    to_user_id = Column(Integer, comment="被评价人ID")
    
    # 评价内容
    rating = Column(Integer, comment="评分 1-5")
    comment = Column(Text, comment="评价内容")
    tags = Column(String, default="", comment="标签，逗号分隔")
    
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
