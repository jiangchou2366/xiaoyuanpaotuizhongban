const api = require('../../utils/api')
const app = getApp()

Page({
  data: {
    orderTypes: ['快递代取', '外卖代买', '文件代送', '购物代买', '其他跑腿'],
    typeIndex: 0,
    formData: {
      title: '',
      description: '',
      pickup_address: '',
      delivery_address: '',
      reward: '',
      remark: ''
    }
  },

  onLoad() {
    this.checkLogin()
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

  // 订单类型选择
  onTypeChange(e) {
    this.setData({
      typeIndex: e.detail.value
    })
  },

  // 表单输入
  onInput(e) {
    const field = e.currentTarget.dataset.field
    this.setData({
      [`formData.${field}`]: e.detail.value
    })
  },

  // 发布订单
  async handlePublish() {
    if (!this.checkLogin()) return

    const { formData, orderTypes, typeIndex } = this.data
    const userInfo = app.globalData.userInfo

    // 验证表单
    if (!formData.title) {
      wx.showToast({ title: '请输入订单标题', icon: 'none' })
      return
    }
    if (!formData.description) {
      wx.showToast({ title: '请输入订单描述', icon: 'none' })
      return
    }
    if (!formData.pickup_address) {
      wx.showToast({ title: '请输入取件地址', icon: 'none' })
      return
    }
    if (!formData.delivery_address) {
      wx.showToast({ title: '请输入送达地址', icon: 'none' })
      return
    }
    if (!formData.reward || formData.reward <= 0) {
      wx.showToast({ title: '请输入正确的报酬', icon: 'none' })
      return
    }

    const orderData = {
      order_type: orderTypes[typeIndex],
      title: formData.title,
      description: formData.description,
      pickup_address: formData.pickup_address,
      delivery_address: formData.delivery_address,
      reward: parseFloat(formData.reward),
      publisher_phone: userInfo.phone,
      remark: formData.remark
    }

    wx.showLoading({ title: '发布中...' })

    try {
      await api.createOrder(orderData)
      wx.hideLoading()
      
      wx.showToast({
        title: '发布成功',
        icon: 'success'
      })

      // 清空表单
      this.setData({
        typeIndex: 0,
        formData: {
          title: '',
          description: '',
          pickup_address: '',
          delivery_address: '',
          reward: '',
          remark: ''
        }
      })

      // 跳转到订单大厅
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
