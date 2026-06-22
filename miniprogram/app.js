App({
  globalData: {
    userInfo: null,
    token: null,
    // 后端 API 地址，需要根据实际情况修改
    apiUrl: 'http://localhost:8000'
  },

  onLaunch() {
    // 小程序启动时检查登录状态
    const token = wx.getStorageSync('token')
    const userInfo = wx.getStorageSync('userInfo')
    
    if (token && userInfo) {
      this.globalData.token = token
      this.globalData.userInfo = userInfo
    }
  },

  // 设置用户信息
  setUserInfo(userInfo, token) {
    this.globalData.userInfo = userInfo
    this.globalData.token = token
    wx.setStorageSync('userInfo', userInfo)
    wx.setStorageSync('token', token)
  },

  // 清除用户信息
  clearUserInfo() {
    this.globalData.userInfo = null
    this.globalData.token = null
    wx.removeStorageSync('userInfo')
    wx.removeStorageSync('token')
  },

  // 检查登录状态
  checkLogin() {
    return !!this.globalData.token
  }
})
