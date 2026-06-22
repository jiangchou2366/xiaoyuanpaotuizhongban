// 工具函数

// 格式化时间
function formatTime(date) {
  const year = date.getFullYear()
  const month = date.getMonth() + 1
  const day = date.getDate()
  const hour = date.getHours()
  const minute = date.getMinutes()
  const second = date.getSeconds()

  return `${[year, month, day].map(formatNumber).join('-')} ${[hour, minute, second].map(formatNumber).join(':')}`
}

function formatNumber(n) {
  n = n.toString()
  return n[1] ? n : `0${n}`
}

// 订单状态映射
const ORDER_STATUS = {
  '待接单': 'pending',
  '已接单': 'accepted',
  '进行中': 'inprogress',
  '已完成': 'completed',
  '已取消': 'cancelled'
}

// 获取状态样式类
function getStatusClass(status) {
  return `status-${ORDER_STATUS[status] || 'pending'}`
}

// 验证手机号
function validatePhone(phone) {
  const reg = /^1[3-9]\d{9}$/
  return reg.test(phone)
}

// 验证密码（至少6位）
function validatePassword(password) {
  return password && password.length >= 6
}

// 节流函数
function throttle(fn, delay = 500) {
  let timer = null
  return function() {
    if (timer) return
    timer = setTimeout(() => {
      fn.apply(this, arguments)
      timer = null
    }, delay)
  }
}

module.exports = {
  formatTime,
  formatNumber,
  getStatusClass,
  validatePhone,
  validatePassword,
  throttle
}
