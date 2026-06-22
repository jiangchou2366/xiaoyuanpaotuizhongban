const api = require('../../utils/api')
const util = require('../../utils/util')
const app = getApp()

Page({
  data: {
    orders: [],
    searchKeyword: '',
    util: util
  },

  onLoad() {
    this.checkLogin()
  },

  onShow() {
    if (app.checkLogin()) {
      this.loadOrders()
    }
  },

  // 检查登录状态
  checkLogin() {
    if (!app.checkLogin()) {
      wx.redirectTo({
        url: '/pages/login/login'
      })
      return false
    }
    return true
  },

  // 加载订单列表
  async loadOrders() {
    wx.showLoading({ title: '加载中...' })
    
    try {
      const res = await api.getOrders(1, 50)
      const userInfo = app.globalData.userInfo
      
      // 为每个订单添加 isMyOrder 属性
      const orders = (res.orders || []).map(order => ({
        ...order,
        isMyOrder: userInfo && order.publisher_phone === userInfo.phone
      }))
      
      this.setData({ orders })
      wx.hideLoading()
    } catch (err) {
      wx.hideLoading()
      wx.showToast({
        title: '加载失败',
        icon: 'none'
      })
    }
  },

  // 搜索输入
  onSearchInput(e) {
    this.setData({
      searchKeyword: e.detail.value
    })
  },

  // 搜索订单
  async handleSearch() {
    const { searchKeyword } = this.data
    
    if (!searchKeyword) {
      this.loadOrders()
      return
    }

    wx.showLoading({ title: '搜索中...' })
    
    try {
      const res = await api.searchOrders(searchKeyword)
      const userInfo = app.globalData.userInfo
      
      // 为每个订单添加 isMyOrder 属性
      const orders = (res.orders || []).map(order => ({
        ...order,
        isMyOrder: userInfo && order.publisher_phone === userInfo.phone
      }))
      
      this.setData({ orders })
      wx.hideLoading()
    } catch (err) {
      wx.hideLoading()
    }
  },

  // 接单
  async handleAccept(e) {
    if (!this.checkLogin()) return

    const orderId = e.currentTarget.dataset.id
    const userInfo = app.globalData.userInfo

    wx.showModal({
      title: '确认接单',
      content: '确定要接这个订单吗？',
      success: async (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '接单中...' })
          
          try {
            await api.acceptOrder(orderId, userInfo.phone)
            wx.hideLoading()
            
            wx.showToast({
              title: '接单成功',
              icon: 'success'
            })
            
            this.loadOrders()
          } catch (err) {
            wx.hideLoading()
          }
        }
      }
    })
  },

  // 下拉刷新
  onPullDownRefresh() {
    this.loadOrders()
    wx.stopPullDownRefresh()
  }
})
