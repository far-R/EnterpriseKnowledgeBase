import request from './request'

export function askQuestion(data) {
  return request.post('/query/ask', data)
}

export function chatConversation(data) {
  return request.post('/query/chat', data)
}

export function summarizeDocuments(data) {
  return request.post('/query/summarize', data)
}

export function getQueryHistory(params) {
  return request.get('/query/history', { params })
}

export function deleteQueryHistory(id) {
  return request.delete(`/query/history/${id}`)
}
