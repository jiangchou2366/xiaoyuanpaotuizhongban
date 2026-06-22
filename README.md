# 校园跑腿系统 v2.0

一个**功能完整、开箱即用**的校园跑腿订单管理系统。

## 项目结构

```
xiaoyuanpaotui/
├── app/
│   ├── models/          # 数据模型
│   │   ├── __init__.py
│   │   └── order.py     # 订单模型
│   ├── routers/         # API路由
│   │   ├── __init__.py
│   │   └── order.py     # 订单API
│   └── schemas/         # 数据验证模型
│       ├── __init__.py
│       └── order.py     # 订单Schemas
├── main.py              # 主应用入口
├── query_db.py          # 数据库查询工具
├── test_orders.py       # 订单API测试脚本
├── requirements.txt     # 项目依赖
├── API使用说明.md        # API详细文档
└── README.md            # 本文件
```

## 功能特性

### ✅ v2.0 全新功能

#### 1. 用户系统
- **JWT 认证**: 安全的 Token 认证机制
- **用户注册/登录**: 手机号 + 密码，密码加密存储
- **个人信息管理**: 昵称、头像、实名认证
- **信用体系**: 信用分、评分、完成率统计

#### 2. 钱包系统
- **余额管理**: 可用余额、冻结金额
- **充值/提现**: 支持钱包操作
- **交易记录**: 完整的交易流水
- **自动结算**: 订单完成后自动转账

#### 3. 订单系统
- **发布订单**: 5种订单类型（快递代取、外卖代买等）
- **智能搜索**: 根据关键词搜索订单
- **订单管理**: 接单、状态更新、取消订单
- **权限控制**: 只有相关用户可操作

#### 4. 评价系统
- **订单评价**: 1-5星评分 + 文字评价
- **标签系统**: 支持多标签
- **信用计算**: 评价影响信用分

#### 5. 数据统计
- **用户统计**: 订单数、完成率、收入支出
- **实时数据**: 动态更新的统计信息

### ✅ 核心特性
- ✅ **完整的 JWT 认证体系**
- ✅ **钱包与交易管理**
- ✅ **评价与信用系统**
- ✅ **订单搜索功能**
- ✅ **完整的权限控制**
- ✅ **数据统计分析**

### 订单类型
- 🚚 快递代取
- 🍔 外卖代买
- 📄 文件代送
- 🛒 购物代买
- 🏃 其他跑腿

### 订单状态流转
```
待接单 → 已接单 → 进行中 → 已完成
   ↓
已取消（仅待接单状态可取消）
```

## 技术栈

框架: FastAPI
数据库: SQLite（开发环境）/ SQLAlchemy ORM
认证: bcrypt 密码加密
API文档: Swagger UI / ReDoc（自动生成）
数据验证: Pydantic


## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

**注意**: 如果安装失败，使用国内镜像：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. 重启服务器

**重要**: 由于添加了新的依赖包，请**重启服务器**：

1. 停止当前运行的服务器（Ctrl+C）
2. 重新启动：

```bash
py -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

或者直接双击 `start.bat` 文件

### 3. 访问 API 文档

服务启动后，访问以下地址：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **欢迎页**: http://localhost:8000/

在 Swagger UI 中可以直接测试所有API接口。

### 4. 运行完整测试

```bash
python test_complete_system.py
```

这个脚本会测试所有功能：
- 用户注册登录
- 钱包充值
- 发布订单
- 接单和完成
- 评价系统
- 交易记录
- 用户统计

## API 接口说明

详细的 API 文档请查看 [API使用说明.md](./API使用说明.md) 或直接访问 http://localhost:8000/docs

### 核心接口

| 功能模块 | 接口 | 方法 | 认证 | 说明 |
|------|------|------|------|------|
| **用户管理** | | | | |
| 用户注册 | `/users/register` | POST | ✖️ | 手机号+密码注册 |
| 用户登录 | `/users/login` | POST | ✖️ | 返回JWT Token |
| 个人信息 | `/users/profile` | GET | ✔️ | 获取当前用户信息 |
| 更新信息 | `/users/profile` | PUT | ✔️ | 更新昵称、头像 |
| 实名认证 | `/users/verify` | POST | ✔️ | 提交实名信息 |
| 用户统计 | `/users/stats` | GET | ✔️ | 订单数、评分等 |
| **钱包系统** | | | | |
| 充值 | `/users/wallet/recharge` | POST | ✔️ | 充值到钱包 |
| 提现 | `/users/wallet/withdraw` | POST | ✔️ | 从钱包提现 |
| 交易记录 | `/users/wallet/transactions` | GET | ✔️ | 查看交易流水 |
| **订单管理** | | | | |
| 发布订单 | `/orders/create` | POST | ✔️ | 发布新订单 |
| 订单列表 | `/orders/list` | GET | ✖️ | 支持筛选分页 |
| 搜索订单 | `/orders/search` | GET | ✖️ | 关键词搜索 |
| 订单详情 | `/orders/{order_id}` | GET | ✖️ | 查看详情 |
| 接单 | `/orders/{order_id}/accept` | POST | ✔️ | 接受订单 |
| 更新状态 | `/orders/{order_id}/status` | PUT | ✔️ | 更新订单状态 |
| 取消订单 | `/orders/{order_id}` | DELETE | ✔️ | 取消待接单订单 |
| 我发布的 | `/orders/my-published` | GET | ✔️ | 查看我发布的订单 |
| 我接的 | `/orders/my-accepted` | GET | ✔️ | 查看我接的订单 |
| **评价系统** | | | | |
| 评价订单 | `/orders/{order_id}/rate` | POST | ✔️ | 对完成订单评价 |
| 查看评价 | `/orders/{order_id}/rating` | GET | ✖️ | 查看订单评价 |

**说明**: 
- ✔️ = 需要 JWT 认证（在 Header 中添加 `Authorization: Bearer {token}`）
- ✖️ = 不需要认证

## 使用示例

### 1. 用户注册

```bash
curl -X POST "http://localhost:8000/users/register" \
  -H "Content-Type: application/json" \
  -d '{"phone": "13800138000", "password": "123456", "nickname": "小明"}'
```

**响应**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user_info": {
    "user_id": 1,
    "phone": "13800138000",
    "nickname": "小明"
  }
}
```

### 2. 钱包充值

```bash
curl -X POST "http://localhost:8000/users/wallet/recharge" \
  -H "Authorization: Bearer {your_token}" \
  -H "Content-Type: application/json" \
  -d '{"amount": 100.0}'
```

### 3. 发布订单

```bash
curl -X POST "http://localhost:8000/orders/create" \
  -H "Authorization: Bearer {your_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "order_type": "快递代取",
    "title": "帮忙取个快递",
    "description": "菜鸟驿站有个快递，帮忙取一下送到宿舍楼下",
    "pickup_address": "菜鸟驿站",
    "delivery_address": "1号宿舍楼下",
    "reward": 5.0,
    "publisher_phone": "13800138000",
    "remark": "取件码: 1234"
  }'
```

### 4. 搜索订单

```bash
curl -X GET "http://localhost:8000/orders/search?keyword=快递&page=1&page_size=10"
```

### 5. 接单

```bash
curl -X POST "http://localhost:8000/orders/1/accept" \
  -H "Authorization: Bearer {your_token}" \
  -H "Content-Type: application/json" \
  -d '{"receiver_phone": "13900139000"}'
```

### 6. 评价订单

```bash
curl -X POST "http://localhost:8000/orders/1/rate" \
  -H "Authorization: Bearer {your_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "rating": 5,
    "comment": "服务很好，速度快！",
    "tags": "速度快,服务好"
  }'

## 数据库

项目使用 SQLite 数据库，数据库文件：`xiaoyuanpaotui.db`

### 查看数据库

```bash
python query_db.py
```

## 后续开发建议

### 短期优化
- [ ] 添加 JWT 认证（替代简单的user_id参数）
- [ ] 订单搜索功能（按标题、描述搜索）
- [ ] 订单距离计算（基于地址）
- [ ] 报酬范围筛选

### 中期功能
- [ ] 用户信息管理（昵称、头像、实名认证）
- [ ] 评价系统（订单完成后评价）
- [ ] 消息通知（订单状态变更通知）
- [ ] 用户信用体系（好评率、完成率）

### 长期规划
- [ ] 支付集成（微信支付、支付宝）
- [ ] 实时消息推送（WebSocket）
- [ ] 地图集成（显示取件和送达位置）
- [ ] 数据统计分析（订单量、收入统计）
- [ ] 移动端应用开发

## 开发者

如有问题或建议，欢迎提出！

## License

MIT
