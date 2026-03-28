import client from './client.js'

export const postsApi = {
  list: (params) => client.get('/posts', { params }),
  get: (slug) => client.get(`/posts/${slug}`),
  create: (data) => client.post('/posts', data),
  update: (id, data) => client.put(`/posts/${id}`, data),
  delete: (id) => client.delete(`/posts/${id}`),
  getComments: (postId) => client.get(`/posts/${postId}/comments`),
}
