// API 请求封装
const app = getApp()

class API {
  constructor() {
    this.baseUrl = app.globalData.apiUrl
  }

  // 通用请求方法
  request(options) {
    return new Promise((resolve, reject) => {
      const { url, method = 'GET', data = {}, needAuth = false } = options
      
      const header = {
        'content-type': 'application/json'
      }

      // 如果需要认证，添加 token
      if (needAuth && app.globalData.token) {
        header['Authorization'] = `Bearer ${app.globalData.token}`
      }

      // 对于 POST/PUT 请求，确保数据是对象格式（微信会自动序列化）
      const requestData = (method === 'POST' || method === 'PUT') ? data : data

      // 调试日志
      console.log('API Request:', {
        url: `${this.baseUrl}${url}`,
        method,
        data: requestData,
        header
      })

      wx.request({
        url: `${this.baseUrl}${url}`,
        method,
        data: requestData,
        header,
        success: (res) => {
          if (res.statusCode >= 200 && res.statusCode < 300) {
            resolve(res.data)
          } else {
            // 详细的错误信息
            console.error('API Error:', res.statusCode, res.data)
            const errorMsg = res.data.detail || JSON.stringify(res.data) || '请求失败'
            wx.showToast({
              title: errorMsg.substring(0, 20),
              icon: 'none',
              duration: 3000
            })
            reject(res.data)
          }
        },
        fail: (err) => {
          wx.showToast({
            title: '网络错误',
            icon: 'none'
          })
          reject(err)
        }
      })
    })
  }

  // 用户注册
  register(phone, password, nickname) {
    return this.request({
      url: '/users/register',
      method: 'POST',
      data: { phone, password, nickname }
    })
  }

  // 用户登录
  login(phone, password) {
    return this.request({
      url: '/users/login',
      method: 'POST',
      data: { phone, password }
    })
  }

  // 获取个人信息
  getProfile() {
    return this.request({
      url: '/users/profile',
      method: 'GET',
      needAuth: true
    })
  }

  // 钱包充值
  recharge(amount) {
    return this.request({
      url: '/users/wallet/recharge',
      method: 'POST',
      data: { amount },
      needAuth: true
    })
  }

  // 获取订单列表
  getOrders(page = 1, pageSize = 20, status = null) {
    let url = `/orders/list?page=${page}&page_size=${pageSize}`
    if (status) {
      url += `&status=${status}`
    }
    return this.request({
      url,
      method: 'GET'
    })
  }

  // 搜索订单
  searchOrders(keyword, page = 1, pageSize = 20) {
    return this.request({
      url: `/orders/search?keyword=${encodeURIComponent(keyword)}&page=${page}&page_size=${pageSize}`,
      method: 'GET'
    })
  }

  // 发布订单
  createOrder(orderData) {
    return this.request({
      url: '/orders/create',
      method: 'POST',
      data: orderData,
      needAuth: true
    })
  }

  // 接单
  acceptOrder(orderId, receiverPhone) {
    return this.request({
      url: `/orders/${orderId}/accept`,
      method: 'POST',
      data: { receiver_phone: receiverPhone },
      needAuth: true
    })
  }

  // 开始订单
  startOrder(orderId) {
    return this.request({
      url: `/orders/${orderId}/start`,
      method: 'POST',
      needAuth: true
    })
  }

  // 完成订单
  finishOrder(orderId) {
    return this.request({
      url: `/orders/${orderId}/finish`,
      method: 'POST',
      needAuth: true
    })
  }

  // 确认完成订单
  completeOrder(orderId) {
    return this.request({
      url: `/orders/${orderId}/complete`,
      method: 'POST',
      needAuth: true
    })
  }

  // 获取我发布的订单
  getMyPublished() {
    return this.request({
      url: '/orders/my-published',
      method: 'GET',
      needAuth: true
    })
  }

  // 获取我接的订单
  getMyAccepted() {
    return this.request({
      url: '/orders/my-accepted',
      method: 'GET',
      needAuth: true
    })
  }

  // 评价订单
  rateOrder(orderId, rating, comment, tags) {
    return this.request({
      url: `/orders/${orderId}/rate`,
      method: 'POST',
      data: { rating, comment, tags },
      needAuth: true
    })
  }

  // 获取订单评价
  getOrderRatings(orderId) {
    return this.request({
      url: `/orders/${orderId}/rating`,
      method: 'GET'
    })
  }
}

module.exports = new API()
