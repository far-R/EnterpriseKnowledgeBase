import request from './request'

export function uploadDocument(formData) {
  return request.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function getDocuments(params) {
  return request.get('/documents', { params })
}

export function getDocument(id) {
  return request.get(`/documents/${id}`)
}

export function updateDocument(id, data) {
  return request.put(`/documents/${id}`, data)
}

export function deleteDocument(id) {
  return request.delete(`/documents/${id}`)
}

export function batchDeleteDocuments(docIds) {
  return request.post('/documents/batch-delete', docIds)
}

export function getDocumentVersions(id) {
  return request.get(`/documents/${id}/versions`)
}

export function archiveDocument(id) {
  return request.put(`/documents/${id}/archive`)
}

export function restoreDocument(id) {
  return request.put(`/documents/${id}/restore`)
}

export function getCategories() {
  return request.get('/documents/categories')
}

export function createCategory(data) {
  return request.post('/documents/categories', data)
}
