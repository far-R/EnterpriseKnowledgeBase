import request from './request'

export function getUsers() {
  return request.get('/users')
}

export function createUser(data) {
  return request.post('/users', data)
}

export function updateUser(id, data) {
  return request.put(`/users/${id}`, data)
}

export function deleteUser(id) {
  return request.delete(`/users/${id}`)
}

export function setUserStatus(id, status) {
  return request.put(`/users/${id}/status`, { status })
}

export function getRoles() {
  return request.get('/users/roles')
}

export function updateRole(roleId, data) {
  return request.put(`/users/roles/${roleId}`, data)
}
