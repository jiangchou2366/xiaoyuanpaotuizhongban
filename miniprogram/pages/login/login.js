const api = require('../../utils/api')
const util = require('../../utils/util')
const app = getApp()

Page({
  data: {
    activeTab: 'login',
    loginPhone: '',
    loginPassword: '',
    regPhone: '',
    regPassword: '',
    regNickname: ''
  },

  onLoad() {
    // 检查是否已登录
    if (app.checkLogin()) {
      wx.switchTab({
        url: '/pages/index/index'
      })
    }
  },

  // 切换标签
  switchTab(e) {
    this.setData({
      activeTab: e.currentTarget.dataset.tab
    })
  },

  // 登录表单输入
  onLoginPhoneInput(e) {
    this.setData({ loginPhone: e.detail.value })
  },

  onLoginPasswordInput(e) {
    this.setData({ loginPassword: e.detail.value })
  },

  // 注册表单输入
  onRegPhoneInput(e) {
    this.setData({ regPhone: e.detail.value })
  },

  onRegPasswordInput(e) {
    this.setData({ regPassword: e.detail.value })
  },

  onRegNicknameInput(e) {
    this.setData({ regNickname: e.detail.value })
  },

  // 登录
  async handleLogin() {
    const { loginPhone, loginPassword } = this.data

    if (!util.validatePhone(loginPhone)) {
      wx.showToast({
        title: '请输入正确的手机号',
        icon: 'none'
      })
      return
    }

    if (!loginPassword) {
      wx.showToast({
        title: '请输入密码',
        icon: 'none'
      })
      return
    }

    wx.showLoading({ title: '登录中...' })

    try {
      const res = await api.login(loginPhone, loginPassword)
      wx.hideLoading()
      
      // 保存用户信息
      app.setUserInfo(res.user_info, res.access_token)
      
      wx.showToast({
        title: '登录成功',
        icon: 'success'
      })

      setTimeout(() => {
        wx.switchTab({
          url: '/pages/index/index'
        })
      }, 1000)
    } catch (err) {
      wx.hideLoading()
    }
  },

  // 注册
  async handleRegister() {
    const { regPhone, regPassword, regNickname } = this.data

    if (!util.validatePhone(regPhone)) {
      wx.showToast({
        title: '请输入正确的手机号',
        icon: 'none'
      })
      return
    }

    if (!util.validatePassword(regPassword)) {
      wx.showToast({
        title: '密码至少6位',
        icon: 'none'
      })
      return
    }

    if (!regNickname) {
      wx.showToast({
        title: '请输入昵称',
        icon: 'none'
      })
      return
    }

    wx.showLoading({ title: '注册中...' })

    try {
      const res = await api.register(regPhone, regPassword, regNickname)
      wx.hideLoading()
      
      // 保存用户信息
      app.setUserInfo(res.user_info, res.access_token)
      
      wx.showToast({
        title: '注册成功',
        icon: 'success'
      })

      setTimeout(() => {
        wx.switchTab({
          url: '/pages/index/index'
        })
      }, 1000)
    } catch (err) {
      wx.hideLoading()
    }
  }
})
