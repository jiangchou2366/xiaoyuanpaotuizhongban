from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional, List
from datetime import datetime
import uuid

from app.models.order import Order, OrderStatus, OrderType
from app.models.user import UserProfile, Transaction, OrderRating
from app.schemas.order import OrderCreate, OrderAccept, OrderResponse, OrderListResponse, OrderStatusUpdate
from app.schemas.user import OrderRatingCreate, OrderRatingResponse
from app.auth import get_current_user, get_db

router = APIRouter(prefix="/orders", tags=["订单管理"])

# 生成订单编号
def generate_order_no():
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_str = str(uuid.uuid4())[:8]
    return f"PT{timestamp}{random_str}"

@router.post("/create", response_model=OrderResponse, summary="发布跑腿订单")
def create_order(
    order_data: OrderCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    发布一个新的跑腿订单，使用JWT认证
    """
    # 验证订单类型
    valid_types = [t.value for t in OrderType]
    if order_data.order_type not in valid_types:
        raise HTTPException(status_code=400, detail=f"无效的订单类型，可选值: {', '.join(valid_types)}")
    
    # 检查用户余额
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user["user_id"]).first()
    if not profile:
        raise HTTPException(status_code=404, detail="用户档案不存在")
    
    if profile.balance < order_data.reward:
        raise HTTPException(status_code=400, detail="余额不足，请充值")
    
    # 创建订单
    new_order = Order(
        order_no=generate_order_no(),
        publisher_id=current_user["user_id"],
        publisher_phone=order_data.publisher_phone,
        order_type=order_data.order_type,
        title=order_data.title,
        description=order_data.description,
        pickup_address=order_data.pickup_address,
        delivery_address=order_data.delivery_address,
        reward=order_data.reward,
        status=OrderStatus.PENDING.value,
        remark=order_data.remark
    )
    
    db.add(new_order)
    
    # 冻结金额
    balance_before = profile.balance
    profile.balance -= order_data.reward
    profile.frozen_balance += order_data.reward
    profile.total_orders_published += 1
    profile.total_expense += order_data.reward
    
    # 记录交易
    transaction = Transaction(
        user_id=current_user["user_id"],
        order_id=new_order.id,
        type="支付",
        amount=order_data.reward,
        balance_before=balance_before,
        balance_after=profile.balance,
        description=f"发布订单：{order_data.title}",
        status="frozen"
    )
    db.add(transaction)
    
    db.commit()
    db.refresh(new_order)
    return new_order

@router.get("/list", response_model=OrderListResponse, summary="获取订单列表")
def get_orders(
    status: Optional[str] = Query(None, description="订单状态筛选"),
    order_type: Optional[str] = Query(None, description="订单类型筛选"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
):
    """
    获取订单列表，支持分页和筛选
    """
    query = db.query(Order)
    
    # 状态筛选
    if status:
        valid_statuses = [s.value for s in OrderStatus]
        if status not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"无效的状态，可选值: {', '.join(valid_statuses)}")
        query = query.filter(Order.status == status)
    
    # 类型筛选
    if order_type:
        valid_types = [t.value for t in OrderType]
        if order_type not in valid_types:
            raise HTTPException(status_code=400, detail=f"无效的订单类型，可选值: {', '.join(valid_types)}")
        query = query.filter(Order.order_type == order_type)
    
    # 总数
    total = query.count()
    
    # 分页
    orders = query.order_by(Order.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        "total": total,
        "orders": orders
    }

@router.get("/my-published", response_model=OrderListResponse, summary="获取我发布的订单")
def get_my_published_orders(
    current_user: dict = Depends(get_current_user),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
):
    """
    获取当前用户发布的所有订单
    """
    query = db.query(Order).filter(Order.publisher_id == current_user["user_id"])
    total = query.count()
    orders = query.order_by(Order.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        "total": total,
        "orders": orders
    }

@router.get("/my-accepted", response_model=OrderListResponse, summary="获取我接的订单")
def get_my_accepted_orders(
    current_user: dict = Depends(get_current_user),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
):
    """
    获取当前用户接单的所有订单
    """
    query = db.query(Order).filter(Order.receiver_id == current_user["user_id"])
    total = query.count()
    orders = query.order_by(Order.accepted_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        "total": total,
        "orders": orders
    }

@router.get("/{order_id}", response_model=OrderResponse, summary="获取订单详情")
def get_order_detail(
    order_id: int,
    db: Session = Depends(get_db)
):
    """
    根据订单ID获取订单详情
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    return order

@router.post("/{order_id}/accept", response_model=OrderResponse, summary="接单")
def accept_order(
    order_id: int,
    accept_data: OrderAccept,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    接受一个待接单的订单
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    if order.status != OrderStatus.PENDING.value:
        raise HTTPException(status_code=400, detail="该订单当前状态不允许接单")
    
    if order.publisher_id == current_user["user_id"]:
        raise HTTPException(status_code=400, detail="不能接自己发布的订单")
    
    # 更新订单状态
    order.receiver_id = current_user["user_id"]
    order.receiver_phone = accept_data.receiver_phone
    order.status = OrderStatus.ACCEPTED.value
    order.accepted_at = datetime.now()
    
    # 更新接单人统计
    receiver_profile = db.query(UserProfile).filter(UserProfile.user_id == current_user["user_id"]).first()
    if receiver_profile:
        receiver_profile.total_orders_accepted += 1
    
    db.commit()
    db.refresh(order)
    
    return order

@router.put("/{order_id}/status", response_model=OrderResponse, summary="更新订单状态")
def update_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    user_id: int = Query(..., description="操作用户ID"),
    db: Session = Depends(get_db)
):
    """
    更新订单状态（只有发单人或接单人可以操作）
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    # 权限校验：只有发单人或接单人可以更新状态
    if user_id != order.publisher_id and user_id != order.receiver_id:
        raise HTTPException(status_code=403, detail="无权限操作此订单")
    
    # 验证状态值
    valid_statuses = [s.value for s in OrderStatus]
    if status_update.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"无效的状态，可选值: {', '.join(valid_statuses)}")
    
    # 更新状态
    order.status = status_update.status
    
    # 如果是完成状态，记录完成时间
    if status_update.status == OrderStatus.COMPLETED.value:
        order.completed_at = datetime.now()
    
    db.commit()
    db.refresh(order)
    
    return order

@router.get("/my/published", response_model=OrderListResponse, summary="我发布的订单")
def get_my_published(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取当前用户发布的所有订单
    """
    orders = db.query(Order).filter(
        Order.publisher_id == current_user["user_id"]
    ).order_by(Order.created_at.desc()).all()
    
    return {
        "total": len(orders),
        "orders": orders
    }

@router.get("/my/accepted", response_model=OrderListResponse, summary="我接收的订单")
def get_my_accepted(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取当前用户接收的所有订单
    """
    orders = db.query(Order).filter(
        Order.receiver_id == current_user["user_id"]
    ).order_by(Order.created_at.desc()).all()
    
    return {
        "total": len(orders),
        "orders": orders
    }

@router.post("/{order_id}/start", response_model=OrderResponse, summary="开始跑腿")
def start_order(
    order_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    接单人开始执行订单
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    if order.receiver_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="只有接单人可以开始订单")
    
    if order.status != OrderStatus.ACCEPTED.value:
        raise HTTPException(status_code=400, detail="订单状态不允许该操作")
    
    order.status = OrderStatus.IN_PROGRESS.value
    db.commit()
    db.refresh(order)
    
    return order

@router.post("/{order_id}/finish", response_model=OrderResponse, summary="完成订单")
def finish_order(
    order_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    接单人标记订单为已完成
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    if order.receiver_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="只有接单人可以完成订单")
    
    if order.status != OrderStatus.IN_PROGRESS.value:
        raise HTTPException(status_code=400, detail="订单状态不允许该操作")
    
    order.status = OrderStatus.COMPLETED.value
    order.completed_at = datetime.now()
    
    # 解冻发布人的钱，转给接单人
    publisher_profile = db.query(UserProfile).filter(UserProfile.user_id == order.publisher_id).first()
    receiver_profile = db.query(UserProfile).filter(UserProfile.user_id == order.receiver_id).first()
    
    if publisher_profile and receiver_profile:
        # 记录交易前余额
        balance_before = receiver_profile.balance
        
        # 发布人：减少冻结金额
        publisher_profile.frozen_balance -= order.reward
        publisher_profile.total_expense += order.reward
        
        # 接单人：增加余额
        receiver_profile.balance += order.reward
        receiver_profile.total_income += order.reward
        receiver_profile.total_orders_completed += 1
        
        # 创建交易记录
        transaction = Transaction(
            user_id=order.receiver_id,
            type="订单收入",
            amount=order.reward,
            balance_before=balance_before,
            balance_after=receiver_profile.balance,
            description=f"订单「{order.title}」收入",
            status="completed"
        )
        db.add(transaction)
    
    db.commit()
    db.refresh(order)
    
    return order

@router.post("/{order_id}/complete", response_model=OrderResponse, summary="确认完成")
def complete_order(
    order_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    发布人确认订单完成
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    if order.publisher_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="只有发布人可以确认完成")
    
    if order.status == OrderStatus.COMPLETED.value:
        return order  # 已经完成，直接返回
    
    if order.status not in [OrderStatus.ACCEPTED.value, OrderStatus.IN_PROGRESS.value]:
        raise HTTPException(status_code=400, detail="订单状态不允许该操作")
    
    order.status = OrderStatus.COMPLETED.value
    order.completed_at = datetime.now()
    
    # 解冻发布人的钱，转给接单人
    publisher_profile = db.query(UserProfile).filter(UserProfile.user_id == order.publisher_id).first()
    receiver_profile = db.query(UserProfile).filter(UserProfile.user_id == order.receiver_id).first()
    
    if publisher_profile and receiver_profile:
        # 记录交易前余额
        balance_before = receiver_profile.balance
        
        # 发布人：减少冻结金额
        publisher_profile.frozen_balance -= order.reward
        publisher_profile.total_expense += order.reward
        publisher_profile.total_orders_completed += 1
        
        # 接单人：增加余额
        receiver_profile.balance += order.reward
        receiver_profile.total_income += order.reward
        receiver_profile.total_orders_completed += 1
        
        # 创建交易记录
        transaction = Transaction(
            user_id=order.receiver_id,
            type="订单收入",
            amount=order.reward,
            balance_before=balance_before,
            balance_after=receiver_profile.balance,
            description=f"订单「{order.title}」收入",
            status="completed"
        )
        db.add(transaction)
    
    db.commit()
    db.refresh(order)
    
    return order

@router.delete("/{order_id}", summary="取消订单")
def cancel_order(
    order_id: int,
    user_id: int = Query(..., description="操作用户ID"),
    db: Session = Depends(get_db)
):
    """
    取消订单（只有发单人可以取消，且订单必须是待接单状态）
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    # 只有发单人可以取消
    if user_id != order.publisher_id:
        raise HTTPException(status_code=403, detail="只有发单人可以取消订单")
    
    # 只有待接单状态可以取消
    if order.status != OrderStatus.PENDING.value:
        raise HTTPException(status_code=400, detail="只有待接单状态的订单可以取消")
    
    order.status = OrderStatus.CANCELLED.value
    db.commit()
    
    return {"message": "订单已取消"}

@router.get("/search", response_model=OrderListResponse, summary="搜索订单")
def search_orders(
    keyword: str = Query(..., description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
):
    """
    根据关键词搜索订单（搜索标题和描述）
    """
    query = db.query(Order).filter(
        or_(
            Order.title.contains(keyword),
            Order.description.contains(keyword),
            Order.pickup_address.contains(keyword),
            Order.delivery_address.contains(keyword)
        )
    )
    
    total = query.count()
    orders = query.order_by(Order.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        "total": total,
        "orders": orders
    }

@router.post("/{order_id}/rate", response_model=OrderRatingResponse, summary="评价订单")
def rate_order(
    order_id: int,
    rating_data: OrderRatingCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    对已完成的订单进行评价
    """
    # 检查订单是否存在
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    # 检查订单是否已完成
    if order.status != OrderStatus.COMPLETED.value:
        raise HTTPException(status_code=400, detail="只能对已完成的订单进行评价")
    
    # 检查是否已评价
    existing_rating = db.query(OrderRating).filter(
        OrderRating.order_id == order_id,
        OrderRating.from_user_id == current_user["user_id"]
    ).first()
    if existing_rating:
        raise HTTPException(status_code=400, detail="已经评价过此订单")
    
    # 确定被评价人
    if current_user["user_id"] == order.publisher_id:
        to_user_id = order.receiver_id
    elif current_user["user_id"] == order.receiver_id:
        to_user_id = order.publisher_id
    else:
        raise HTTPException(status_code=403, detail="只有发单人或接单人可以评价")
    
    # 创建评价
    new_rating = OrderRating(
        order_id=order_id,
        from_user_id=current_user["user_id"],
        to_user_id=to_user_id,
        rating=rating_data.rating,
        comment=rating_data.comment,
        tags=rating_data.tags
    )
    db.add(new_rating)
    
    # 更新被评价人的信用分
    to_user_profile = db.query(UserProfile).filter(UserProfile.user_id == to_user_id).first()
    if to_user_profile:
        # 计算新的平均评分
        total_rating = to_user_profile.total_rating * to_user_profile.rating_count + rating_data.rating
        to_user_profile.rating_count += 1
        to_user_profile.total_rating = total_rating / to_user_profile.rating_count
        
        # 根据评分调整信用分
        if rating_data.rating >= 4:
            to_user_profile.credit_score += 1
        elif rating_data.rating <= 2:
            to_user_profile.credit_score -= 2
    
    db.commit()
    db.refresh(new_rating)
    
    return new_rating

@router.get("/{order_id}/rating", response_model=List[OrderRatingResponse], summary="获取订单评价")
def get_order_ratings(
    order_id: int,
    db: Session = Depends(get_db)
):
    """
    获取订单的所有评价
    """
    ratings = db.query(OrderRating).filter(OrderRating.order_id == order_id).all()
    return ratings
