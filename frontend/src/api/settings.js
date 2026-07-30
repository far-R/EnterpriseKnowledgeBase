import request from './request'

/**
 * 获取系统设置
 */
export const getSettings = () => {
  return request.get('/settings')
}

/**
 * 更新系统设置
 */
export const updateSettings = (data) => {
  return request.post('/settings', data)
}

/**
 * 重建索引
 */
export const rebuildIndex = (category = 'default') => {
  return request.post('/index/build', null, { params: { category } })
}

/**
 * 获取索引状态
 */
export const getIndexStatus = () => {
  return request.get('/index/status')
}
