import http from './http'

export function fetchPosts(params = {}) {
  return http.get('/posts', { params }).then((res) => res.data)
}

export function fetchPost(id) {
  return http.get(`/posts/${id}`).then((res) => res.data)
}

export function createPost(payload) {
  return http.post('/posts', payload).then((res) => res.data)
}

export function updatePost(id, payload) {
  return http.put(`/posts/${id}`, payload).then((res) => res.data)
}

export function deletePost(id) {
  return http.delete(`/posts/${id}`)
}

export function fetchCategories() {
  return http.get('/categories').then((res) => res.data)
}

export function createCategory(payload) {
  return http.post('/categories', payload).then((res) => res.data)
}

export function deleteCategory(id) {
  return http.delete(`/categories/${id}`)
}

export function fetchTags() {
  return http.get('/tags').then((res) => res.data)
}

export function createTag(payload) {
  return http.post('/tags', payload).then((res) => res.data)
}

export function deleteTag(id) {
  return http.delete(`/tags/${id}`)
}

