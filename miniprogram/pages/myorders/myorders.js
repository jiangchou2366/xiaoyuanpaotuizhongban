const api = require('../../utils/api')
const util = require('../../utils/util')
const app = getApp()

Page({
  data: {
    activeTab: 'published',
    publishedOrders: [],
    acceptedOrders: [],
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

  // 切换标签
  switchTab(e) {
    const tab = e.currentTarget.dataset.tab
    this.setData({ activeTab: tab })
    this.loadOrders()
  },

  // 加载订单
  async loadOrders() {
    const { activeTab } = this.data
    wx.showLoading({ title: '加载中...' })

    try {
      if (activeTab === 'published') {
        const res = await api.getMyPublished()
        this.setData({ publishedOrders: res.orders || [] })
      } else {
        const res = await api.getMyAccepted()
        this.setData({ acceptedOrders: res.orders || [] })
      }
      wx.hideLoading()
    } catch (err) {
      wx.hideLoading()
    }
  },

  // 开始订单
  async handleStart(e) {
    const orderId = e.currentTarget.dataset.id
    
    wx.showLoading({ title: '处理中...' })
    try {
      await api.startOrder(orderId)
      wx.hideLoading()
      wx.showToast({ title: '已开始跑腿', icon: 'success' })
      this.loadOrders()
    } catch (err) {
      wx.hideLoading()
    }
  },

  // 完成订单
  async handleFinish(e) {
    const orderId = e.currentTarget.dataset.id
    
    wx.showModal({
      title: '确认完成',
      content: '确认已完成订单？',
      success: async (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '处理中...' })
          try {
            await api.finishOrder(orderId)
            wx.hideLoading()
            wx.showToast({ title: '订单已完成', icon: 'success' })
            this.loadOrders()
          } catch (err) {
            wx.hideLoading()
          }
        }
      }
    })
  },

  // 确认完成（发布者）
  async handleComplete(e) {
    const orderId = e.currentTarget.dataset.id
    
    wx.showModal({
      title: '确认完成',
      content: '确认订单已完成？',
      success: async (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '处理中...' })
          try {
            await api.completeOrder(orderId)
            wx.hideLoading()
            wx.showToast({ title: '订单已确认完成', icon: 'success' })
            this.loadOrders()
          } catch (err) {
            wx.hideLoading()
          }
        }
      }
    })
  },

  // 评价订单
  handleRate(e) {
    const orderId = e.currentTarget.dataset.id
    const title = e.currentTarget.dataset.title
    
    wx.navigateTo({
      url: `/pages/rate/rate?orderId=${orderId}&title=${encodeURIComponent(title)}`
    })
  },

  // 查看评价
  async handleViewRating(e) {
    const orderId = e.currentTarget.dataset.id
    
    wx.showLoading({ title: '加载中...' })
    
    try {
      const ratings = await api.getOrderRatings(orderId)
      wx.hideLoading()
      
      if (!ratings || ratings.length === 0) {
        wx.showToast({
          title: '该订单暂无评价',
          icon: 'none'
        })
        return
      }
      
      // 构建评价内容
      let content = ''
      ratings.forEach((rating, index) => {
        const stars = '⭐'.repeat(rating.rating)
        content += `\n\n评价${index + 1}:\n`
        content += `评分: ${stars} (${rating.rating}分)\n`
        if (rating.comment) {
          content += `内容: ${rating.comment}\n`
        }
        if (rating.tags) {
          content += `标签: ${rating.tags}`
        }
      })
      
      // 显示评价弹窗
      wx.showModal({
        title: '订单评价',
        content: content.trim(),
        showCancel: false,
        confirmText: '知道了'
      })
      
    } catch (err) {
      wx.hideLoading()
      wx.showToast({
        title: '获取评价失败',
        icon: 'none'
      })
    }
  },

  // 下拉刷新
  onPullDownRefresh() {
    this.loadOrders()
    wx.stopPullDownRefresh()
  }
})
