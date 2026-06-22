const api = require('../../utils/api')
const app = getApp()

Page({
  data: {
    orderId: null,
    orderTitle: '',
    rating: 5,
    comment: '',
    tagList: ['服务好', '速度快', '态度好', '准时送达', '细心负责'],
    selectedTags: []
  },

  onLoad(options) {
    this.setData({
      orderId: options.orderId,
      orderTitle: decodeURIComponent(options.title || '')
    })
  },

  // 选择评分
  handleRating(e) {
    this.setData({
      rating: e.currentTarget.dataset.rating
    })
  },

  // 输入评价内容
  onCommentInput(e) {
    this.setData({
      comment: e.detail.value
    })
  },

  // 切换标签
  toggleTag(e) {
    const tag = e.currentTarget.dataset.tag
    let selectedTags = [...this.data.selectedTags]
    const index = selectedTags.indexOf(tag)
    
    console.log('点击标签:', tag)
    console.log('当前选中:', selectedTags)
    
    if (index > -1) {
      selectedTags = selectedTags.filter(t => t !== tag)
    } else {
      selectedTags.push(tag)
    }
    
    console.log('更新后:', selectedTags)
    this.setData({ selectedTags })
  },

  // 提交评价
  async submitRating() {
    const { orderId, rating, comment, selectedTags } = this.data

    if (!comment) {
      wx.showToast({
        title: '请输入评价内容',
        icon: 'none'
      })
      return
    }

    wx.showLoading({ title: '提交中...' })

    try {
      await api.rateOrder(orderId, rating, comment, selectedTags.join(','))
      wx.hideLoading()
      
      wx.showToast({
        title: '评价成功',
        icon: 'success'
      })

      setTimeout(() => {
        wx.navigateBack()
      }, 1500)
    } catch (err) {
      wx.hideLoading()
    }
  }
})
