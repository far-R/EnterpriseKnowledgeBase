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

export function getCategory(catId) {
  return request.get(`/documents/categories/${catId}`)
}

export function createCategory(data) {
  return request.post('/documents/categories', data)
}

export function updateCategory(catId, data) {
  return request.put(`/documents/categories/${catId}`, data)
}

// moveTo 为空时后端把文档迁到默认分类
export function deleteCategory(catId, moveTo) {
  return request.delete(`/documents/categories/${catId}`, {
    params: moveTo ? { move_to: moveTo } : {},
  })
}

export function moveDocuments(docIds, categoryId) {
  return request.post('/documents/categories/move-documents', {
    doc_ids: docIds,
    category_id: categoryId,
  })
}
