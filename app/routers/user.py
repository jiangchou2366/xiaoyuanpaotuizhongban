from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from app.auth import (
    get_password_hash, 
    verify_password, 
    create_access_token,
    get_current_user,
    get_db
)
from app.schemas.user import (
    UserRegister, UserLogin, Token, UserProfileUpdate,
    UserVerification, UserProfileResponse, WalletOperation,
    TransactionResponse, OrderRatingCreate, OrderRatingResponse
)
from app.models.user import UserProfile, Transaction, OrderRating

router = APIRouter(prefix="/users", tags=["用户管理"])

# 导入 User 模型需要在路由函数中，避免循环导入
def get_user_model():
    from main import User
    return User

@router.post("/register", response_model=Token, summary="用户注册")
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """
    用户注册，自动创建用户档案
    """
    User = get_user_model()
    
    # 检查用户是否已存在
    existing_user = db.query(User).filter(User.phone == user_data.phone).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="手机号已注册")
    
    # 创建新用户
    hashed_password = get_password_hash(user_data.password)
    new_user = User(phone=user_data.phone, password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # 创建用户档案
    nickname = user_data.nickname or f"用户{new_user.id}"
    user_profile = UserProfile(
        user_id=new_user.id,
        nickname=nickname
    )
    db.add(user_profile)
    db.commit()
    
    # 生成 token
    access_token = create_access_token(
        data={"user_id": new_user.id, "phone": new_user.phone}
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_info": {
            "user_id": new_user.id,
            "phone": new_user.phone,
            "nickname": nickname
        }
    }

@router.post("/login", response_model=Token, summary="用户登录")
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """
    用户登录，返回 JWT token
    """
    User = get_user_model()
    
    # 查询用户
    user = db.query(User).filter(User.phone == user_data.phone).first()
    if not user or not verify_password(user_data.password, user.password):
        raise HTTPException(status_code=400, detail="手机号或密码错误")
    
    # 获取用户档案
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    if not profile:
        # 如果没有档案，创建一个
        profile = UserProfile(user_id=user.id, nickname=f"用户{user.id}")
        db.add(profile)
        db.commit()
    
    # 生成 token
    access_token = create_access_token(
        data={"user_id": user.id, "phone": user.phone}
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_info": {
            "user_id": user.id,
            "phone": user.phone,
            "nickname": profile.nickname
        }
    }

@router.get("/profile", response_model=UserProfileResponse, summary="获取个人信息")
def get_profile(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取当前登录用户的详细信息
    """
    User = get_user_model()
    
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="用户档案不存在")
    
    return UserProfileResponse(
        user_id=user.id,
        phone=user.phone,
        nickname=profile.nickname,
        avatar=profile.avatar,
        real_name=profile.real_name,
        is_verified=profile.is_verified,
        balance=profile.balance,
        frozen_balance=profile.frozen_balance,
        credit_score=profile.credit_score,
        total_orders_published=profile.total_orders_published,
        total_orders_accepted=profile.total_orders_accepted,
        total_orders_completed=profile.total_orders_completed,
        total_rating=profile.total_rating,
        rating_count=profile.rating_count,
        total_income=profile.total_income,
        total_expense=profile.total_expense,
        created_at=profile.created_at
    )

@router.put("/profile", summary="更新个人信息")
def update_profile(
    profile_data: UserProfileUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新个人信息（昵称、头像等）
    """
    profile = db.query(UserProfile).filter(
        UserProfile.user_id == current_user["user_id"]
    ).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="用户档案不存在")
    
    if profile_data.nickname:
        profile.nickname = profile_data.nickname
    if profile_data.avatar:
        profile.avatar = profile_data.avatar
    
    db.commit()
    return {"message": "更新成功"}

@router.post("/verify", summary="实名认证")
def verify_identity(
    verify_data: UserVerification,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    实名认证
    """
    profile = db.query(UserProfile).filter(
        UserProfile.user_id == current_user["user_id"]
    ).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="用户档案不存在")
    
    if profile.is_verified:
        raise HTTPException(status_code=400, detail="已经完成实名认证")
    
    # TODO: 这里应该调用真实的身份验证接口
    profile.real_name = verify_data.real_name
    profile.id_card = verify_data.id_card
    profile.is_verified = True
    profile.credit_score += 10  # 实名认证增加信用分
    
    db.commit()
    return {"message": "实名认证成功"}

@router.post("/wallet/recharge", summary="钱包充值")
def recharge_wallet(
    operation: WalletOperation,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    钱包充值
    """
    profile = db.query(UserProfile).filter(
        UserProfile.user_id == current_user["user_id"]
    ).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="用户档案不存在")
    
    # 记录交易前余额
    balance_before = profile.balance
    
    # 更新余额
    profile.balance += operation.amount
    
    # 创建交易记录
    transaction = Transaction(
        user_id=current_user["user_id"],
        type="充值",
        amount=operation.amount,
        balance_before=balance_before,
        balance_after=profile.balance,
        description=f"钱包充值 {operation.amount} 元",
        status="completed"
    )
    db.add(transaction)
    db.commit()
    
    return {
        "message": "充值成功",
        "balance": profile.balance
    }

@router.post("/wallet/withdraw", summary="钱包提现")
def withdraw_wallet(
    operation: WalletOperation,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    钱包提现
    """
    profile = db.query(UserProfile).filter(
        UserProfile.user_id == current_user["user_id"]
    ).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="用户档案不存在")
    
    # 检查余额
    if profile.balance < operation.amount:
        raise HTTPException(status_code=400, detail="余额不足")
    
    # 记录交易前余额
    balance_before = profile.balance
    
    # 更新余额
    profile.balance -= operation.amount
    profile.total_income -= operation.amount
    
    # 创建交易记录
    transaction = Transaction(
        user_id=current_user["user_id"],
        type="提现",
        amount=operation.amount,
        balance_before=balance_before,
        balance_after=profile.balance,
        description=f"钱包提现 {operation.amount} 元",
        status="completed"
    )
    db.add(transaction)
    db.commit()
    
    return {
        "message": "提现成功",
        "balance": profile.balance
    }

@router.get("/wallet/transactions", response_model=List[TransactionResponse], summary="交易记录")
def get_transactions(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取交易记录
    """
    query = db.query(Transaction).filter(
        Transaction.user_id == current_user["user_id"]
    )
    
    transactions = query.order_by(
        Transaction.created_at.desc()
    ).offset((page - 1) * page_size).limit(page_size).all()
    
    return transactions

@router.get("/stats", summary="用户统计")
def get_user_stats(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取用户统计数据
    """
    profile = db.query(UserProfile).filter(
        UserProfile.user_id == current_user["user_id"]
    ).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="用户档案不存在")
    
    return {
        "total_orders_published": profile.total_orders_published,
        "total_orders_accepted": profile.total_orders_accepted,
        "total_orders_completed": profile.total_orders_completed,
        "completion_rate": (
            profile.total_orders_completed / profile.total_orders_accepted * 100 
            if profile.total_orders_accepted > 0 else 0
        ),
        "average_rating": profile.total_rating,
        "rating_count": profile.rating_count,
        "credit_score": profile.credit_score,
        "total_income": profile.total_income,
        "total_expense": profile.total_expense
    }
