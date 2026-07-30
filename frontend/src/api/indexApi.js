import request from './request'

export function getIndexStatus() {
  return request.get('/index/status')
}

export function rebuildIndex(category = 'default') {
  return request.post('/index/build', null, { params: { category } })
}

export function cleanIndex() {
  return request.post('/index/clean')
}
