"""
完整系统测试脚本 + 测试报告生成器
校园跑腿系统 v2.0
"""
import requests
import json
from datetime import datetime
import time

BASE_URL = "http://localhost:8000"

# 测试结果记录
test_results = []
user1_token = None
user2_token = None

class TestResult:
    def __init__(self, name, status, response_code, message="", details=""):
        self.name = name
        self.status = status  # "✅ PASS" 或 "❌ FAIL"
        self.response_code = response_code
        self.message = message
        self.details = details
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def record_test(name, status, response_code, message="", details=""):
    """记录测试结果"""
    test_results.append(TestResult(name, status, response_code, message, details))
    
def print_response(title, response):
    """打印响应结果"""
    print(f"\n{'='*60}")
    print(f"📋 {title}")
    print(f"{'='*60}")
    print(f"状态码: {response.status_code}")
    try:
        data = response.json()
        print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
        return data
    except:
        print(f"响应: {response.text}")
        return response.text

def test_user_register():
    """测试用户注册"""
    global user1_token, user2_token
    
    print("\n\n" + "🔹"*30)
    print("第一步：用户注册测试")
    print("🔹"*30)
    
    # 注册用户1
    url = f"{BASE_URL}/users/register"
    data = {
        "phone": f"138{int(time.time()) % 100000000:08d}",
        "password": "123456",
        "nickname": "测试用户-发单人"
    }
    
    try:
        response = requests.post(url, json=data)
        result = print_response("注册用户1（发单人）", response)
        
        if response.status_code == 200:
            user1_token = result['access_token']
            record_test("用户注册-发单人", "✅ PASS", 200, "注册成功", f"用户ID: {result['user_info']['user_id']}")
        else:
            record_test("用户注册-发单人", "❌ FAIL", response.status_code, "注册失败", str(result))
    except Exception as e:
        record_test("用户注册-发单人", "❌ FAIL", 0, "请求异常", str(e))
        return False
    
    # 注册用户2
    data = {
        "phone": f"138{int(time.time()) % 100000000 + 1:08d}",
        "password": "123456",
        "nickname": "测试用户-接单人"
    }
    
    try:
        response = requests.post(url, json=data)
        result = print_response("注册用户2（接单人）", response)
        
        if response.status_code == 200:
            user2_token = result['access_token']
            record_test("用户注册-接单人", "✅ PASS", 200, "注册成功", f"用户ID: {result['user_info']['user_id']}")
        else:
            record_test("用户注册-接单人", "❌ FAIL", response.status_code, "注册失败", str(result))
    except Exception as e:
        record_test("用户注册-接单人", "❌ FAIL", 0, "请求异常", str(e))
        return False
    
    return True

def test_user_profile():
    """测试获取用户信息"""
    print("\n\n" + "🔹"*30)
    print("第二步：查看用户信息")
    print("🔹"*30)
    
    url = f"{BASE_URL}/users/profile"
    headers = {"Authorization": f"Bearer {user1_token}"}
    
    try:
        response = requests.get(url, headers=headers)
        result = print_response("获取用户1个人信息", response)
        
        if response.status_code == 200:
            record_test("获取用户信息", "✅ PASS", 200, "获取成功", f"昵称: {result['nickname']}, 余额: {result['balance']}")
        else:
            record_test("获取用户信息", "❌ FAIL", response.status_code, "获取失败", str(result))
    except Exception as e:
        record_test("获取用户信息", "❌ FAIL", 0, "请求异常", str(e))

def test_wallet_recharge():
    """测试钱包充值"""
    print("\n\n" + "🔹"*30)
    print("第三步：钱包充值")
    print("🔹"*30)
    
    url = f"{BASE_URL}/users/wallet/recharge"
    headers = {"Authorization": f"Bearer {user1_token}"}
    data = {"amount": 100.0}
    
    try:
        response = requests.post(url, json=data, headers=headers)
        result = print_response("用户1充值100元", response)
        
        if response.status_code == 200:
            record_test("钱包充值", "✅ PASS", 200, "充值成功", f"充值金额: 100元")
        else:
            record_test("钱包充值", "❌ FAIL", response.status_code, "充值失败", str(result))
    except Exception as e:
        record_test("钱包充值", "❌ FAIL", 0, "请求异常", str(e))

def test_create_order():
    """测试创建订单"""
    print("\n\n" + "🔹"*30)
    print("第四步：发布订单")
    print("🔹"*30)
    
    url = f"{BASE_URL}/orders/create"
    headers = {"Authorization": f"Bearer {user1_token}"}
    data = {
        "order_type": "快递代取",
        "title": "【测试】帮忙取个快递",
        "description": "菜鸟驿站有个快递，帮忙取一下送到宿舍楼下",
        "pickup_address": "菜鸟驿站",
        "delivery_address": "1号宿舍楼下",
        "reward": 5.0,
        "publisher_phone": "13800138001",
        "remark": "取件码: 1234"
    }
    
    try:
        response = requests.post(url, json=data, headers=headers)
        result = print_response("发布订单", response)
        
        if response.status_code == 200:
            order_id = result['id']
            record_test("发布订单", "✅ PASS", 200, "发布成功", f"订单ID: {order_id}, 订单号: {result['order_no']}")
            return order_id
        else:
            record_test("发布订单", "❌ FAIL", response.status_code, "发布失败", str(result))
    except Exception as e:
        record_test("发布订单", "❌ FAIL", 0, "请求异常", str(e))
    
    return None

def test_get_orders():
    """测试获取订单列表"""
    print("\n\n" + "🔹"*30)
    print("第五步：获取订单列表")
    print("🔹"*30)
    
    url = f"{BASE_URL}/orders/list?page=1&page_size=10"
    
    try:
        response = requests.get(url)
        result = print_response("获取订单列表", response)
        
        if response.status_code == 200:
            count = len(result.get('orders', []))
            record_test("获取订单列表", "✅ PASS", 200, "获取成功", f"订单数量: {count}")
        else:
            record_test("获取订单列表", "❌ FAIL", response.status_code, "获取失败", str(result))
    except Exception as e:
        record_test("获取订单列表", "❌ FAIL", 0, "请求异常", str(e))

def test_accept_order(order_id):
    """测试接单"""
    print("\n\n" + "🔹"*30)
    print("第六步：接单")
    print("🔹"*30)
    
    url = f"{BASE_URL}/orders/{order_id}/accept"
    headers = {"Authorization": f"Bearer {user2_token}"}
    data = {"receiver_phone": "13800138002"}
    
    try:
        response = requests.post(url, json=data, headers=headers)
        result = print_response(f"用户2接单 (订单ID: {order_id})", response)
        
        if response.status_code == 200:
            record_test("接单", "✅ PASS", 200, "接单成功", f"订单ID: {order_id}, 状态: {result['status']}")
        else:
            record_test("接单", "❌ FAIL", response.status_code, "接单失败", str(result))
    except Exception as e:
        record_test("接单", "❌ FAIL", 0, "请求异常", str(e))

def test_start_order(order_id):
    """测试开始订单"""
    print("\n\n" + "🔹"*30)
    print("第七步：开始订单")
    print("🔹"*30)
    
    url = f"{BASE_URL}/orders/{order_id}/start"
    headers = {"Authorization": f"Bearer {user2_token}"}
    
    try:
        response = requests.post(url, headers=headers)
        result = print_response(f"接单人开始订单 (订单ID: {order_id})", response)
        
        if response.status_code == 200:
            record_test("开始订单-接单人", "✅ PASS", 200, "开始成功", f"订单状态: {result['status']}")
        else:
            record_test("开始订单-接单人", "❌ FAIL", response.status_code, "开始失败", str(result))
            return False
    except Exception as e:
        record_test("开始订单-接单人", "❌ FAIL", 0, "请求异常", str(e))
        return False
    
    return True

def test_finish_order(order_id):
    """测试完成订单"""
    print("\n\n" + "🔹"*30)
    print("第八步：完成订单")
    print("🔹"*30)
    
    url = f"{BASE_URL}/orders/{order_id}/finish"
    headers = {"Authorization": f"Bearer {user2_token}"}
    
    try:
        response = requests.post(url, headers=headers)
        result = print_response(f"接单人完成订单 (订单ID: {order_id})", response)
        
        if response.status_code == 200:
            record_test("完成订单-接单人", "✅ PASS", 200, "完成成功", f"订单状态: {result['status']}")
        else:
            record_test("完成订单-接单人", "❌ FAIL", response.status_code, "完成失败", str(result))
            return False
    except Exception as e:
        record_test("完成订单-接单人", "❌ FAIL", 0, "请求异常", str(e))
        return False
    
    return True

def test_complete_order(order_id):
    """测试确认完成订单"""
    print("\n\n" + "🔹"*30)
    print("第九步：确认完成订单")
    print("🔹"*30)
    
    url = f"{BASE_URL}/orders/{order_id}/complete"
    headers = {"Authorization": f"Bearer {user1_token}"}
    
    try:
        response = requests.post(url, headers=headers)
        result = print_response(f"发单人确认完成 (订单ID: {order_id})", response)
        
        if response.status_code == 200:
            record_test("确认完成-发单人", "✅ PASS", 200, "确认成功", f"订单状态: {result['status']}")
        else:
            record_test("确认完成-发单人", "❌ FAIL", response.status_code, "确认失败", str(result))
    except Exception as e:
        record_test("确认完成-发单人", "❌ FAIL", 0, "请求异常", str(e))

def test_rate_order(order_id):
    """测试评价订单"""
    print("\n\n" + "🔹"*30)
    print("第十步：评价订单")
    print("🔹"*30)
    
    url = f"{BASE_URL}/orders/{order_id}/rate"
    headers = {"Authorization": f"Bearer {user1_token}"}
    data = {
        "rating": 5,
        "comment": "服务很好，速度快！非常满意！",
        "tags": "速度快,服务好,态度好"
    }
    
    try:
        response = requests.post(url, json=data, headers=headers)
        result = print_response(f"发单人评价接单人 (订单ID: {order_id})", response)
        
        if response.status_code == 200:
            record_test("订单评价", "✅ PASS", 200, "评价成功", f"评分: 5星")
        else:
            record_test("订单评价", "❌ FAIL", response.status_code, "评价失败", str(result))
    except Exception as e:
        record_test("订单评价", "❌ FAIL", 0, "请求异常", str(e))

def test_get_transactions():
    """测试交易记录"""
    print("\n\n" + "🔹"*30)
    print("第十一步：查看交易记录")
    print("🔹"*30)
    
    url = f"{BASE_URL}/users/wallet/transactions?page=1&page_size=10"
    headers = {"Authorization": f"Bearer {user1_token}"}
    
    try:
        response = requests.get(url, headers=headers)
        result = print_response("用户1的交易记录", response)
        
        if response.status_code == 200:
            count = len(result)
            record_test("查看交易记录", "✅ PASS", 200, "获取成功", f"交易记录数: {count}")
        else:
            record_test("查看交易记录", "❌ FAIL", response.status_code, "获取失败", str(result))
    except Exception as e:
        record_test("查看交易记录", "❌ FAIL", 0, "请求异常", str(e))

def test_user_stats():
    """测试用户统计"""
    print("\n\n" + "🔹"*30)
    print("第十二步：查看用户统计")
    print("🔹"*30)
    
    url = f"{BASE_URL}/users/stats"
    headers = {"Authorization": f"Bearer {user1_token}"}
    
    try:
        response = requests.get(url, headers=headers)
        result = print_response("用户1的统计数据", response)
        
        if response.status_code == 200:
            record_test("用户统计-发单人", "✅ PASS", 200, "获取成功", 
                       f"发布: {result['total_orders_published']}, 完成: {result['total_orders_completed']}")
        else:
            record_test("用户统计-发单人", "❌ FAIL", response.status_code, "获取失败", str(result))
    except Exception as e:
        record_test("用户统计-发单人", "❌ FAIL", 0, "请求异常", str(e))
    
    # 测试用户2的统计
    headers = {"Authorization": f"Bearer {user2_token}"}
    try:
        response = requests.get(url, headers=headers)
        result = print_response("用户2的统计数据", response)
        
        if response.status_code == 200:
            record_test("用户统计-接单人", "✅ PASS", 200, "获取成功", 
                       f"接单: {result['total_orders_accepted']}, 完成: {result['total_orders_completed']}")
        else:
            record_test("用户统计-接单人", "❌ FAIL", response.status_code, "获取失败", str(result))
    except Exception as e:
        record_test("用户统计-接单人", "❌ FAIL", 0, "请求异常", str(e))

def generate_report():
    """生成测试报告"""
    report = []
    report.append("="*80)
    report.append("📊 校园跑腿系统 v2.0 - 完整功能测试报告")
    report.append("="*80)
    report.append(f"\n生成时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}")
    report.append(f"测试环境: {BASE_URL}")
    report.append(f"\n总测试项: {len(test_results)}")
    
    passed = sum(1 for r in test_results if "PASS" in r.status)
    failed = sum(1 for r in test_results if "FAIL" in r.status)
    
    report.append(f"通过: {passed} 项 ✅")
    report.append(f"失败: {failed} 项 ❌")
    report.append(f"通过率: {passed/len(test_results)*100:.1f}%")
    
    report.append("\n" + "="*80)
    report.append("📋 详细测试结果")
    report.append("="*80 + "\n")
    
    for i, result in enumerate(test_results, 1):
        report.append(f"{i}. {result.status} {result.name}")
        report.append(f"   时间: {result.timestamp}")
        report.append(f"   状态码: {result.response_code}")
        report.append(f"   消息: {result.message}")
        if result.details:
            report.append(f"   详情: {result.details}")
        report.append("")
    
    report.append("="*80)
    report.append("✨ 测试完成")
    report.append("="*80)
    
    return "\n".join(report)

def save_report(report):
    """保存测试报告到文件"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"测试报告_{timestamp}.txt"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n\n📄 测试报告已保存到: {filename}")
    return filename

if __name__ == "__main__":
    print("="*80)
    print("🚀 校园跑腿系统 v2.0 - 完整功能测试启动")
    print("="*80)
    
    try:
        # 执行测试流程
        if not test_user_register():
            print("\n❌ 用户注册失败，终止测试")
        else:
            test_user_profile()
            test_wallet_recharge()
            order_id = test_create_order()
            
            if order_id:
                test_get_orders()
                test_accept_order(order_id)
                
                # 添加开始订单步骤
                if test_start_order(order_id):
                    if test_finish_order(order_id):
                        test_complete_order(order_id)
                        test_rate_order(order_id)
                
                test_get_transactions()
                test_user_stats()
            
            # 生成并保存报告
            report = generate_report()
            print("\n\n" + report)
            save_report(report)
            
    except Exception as e:
        print(f"\n❌ 测试出错: {str(e)}")
        import traceback
        traceback.print_exc()