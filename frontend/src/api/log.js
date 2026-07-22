import request from './request'

export function getOperationLogs(params) {
  return request.get('/logs/operations', { params })
}

export function getQueryLogs(params) {
  return request.get('/logs/queries', { params })
}

export function getQueryStats() {
  return request.get('/logs/stats')
}
