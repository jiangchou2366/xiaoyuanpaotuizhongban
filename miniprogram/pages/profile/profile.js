const api = require('../../utils/api')
const app = getApp()

Page({
  data: {
    userInfo: {}
  },

  onLoad() {
    this.checkLogin()
  },

  onShow() {
    if (app.checkLogin()) {
      this.loadProfile()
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

  // 加载用户信息
  async loadProfile() {
    try {
      const res = await api.getProfile()
      this.setData({
        userInfo: res
      })
    } catch (err) {
      console.error('加载用户信息失败', err)
    }
  },

  // 充值
  handleRecharge() {
    wx.showModal({
      title: '充值',
      editable: true,
      placeholderText: '请输入充值金额',
      success: async (res) => {
        if (res.confirm && res.content) {
          const amount = parseFloat(res.content)
          
          if (isNaN(amount) || amount <= 0) {
            wx.showToast({
              title: '请输入正确的金额',
              icon: 'none'
            })
            return
          }

          wx.showLoading({ title: '充值中...' })
          
          try {
            await api.recharge(amount)
            wx.hideLoading()
            
            wx.showToast({
              title: '充值成功',
              icon: 'success'
            })
            
            this.loadProfile()
          } catch (err) {
            wx.hideLoading()
          }
        }
      }
    })
  },

  // 关于系统
  showAbout() {
    wx.showModal({
      title: '校园跑腿系统',
      content: '版本：v2.0\n\n一个功能完整的校园跑腿订单管理系统，支持订单发布、接单、评价等功能。',
      showCancel: false
    })
  },

  // 退出登录
  handleLogout() {
    wx.showModal({
      title: '退出登录',
      content: '确定要退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          app.clearUserInfo()
          wx.reLaunch({
            url: '/pages/login/login'
          })
        }
      }
    })
  }
})
