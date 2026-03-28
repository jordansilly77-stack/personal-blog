import client from './client.js'

export const commentsApi = {
  create: (data) => client.post('/comments', data),
  delete: (id) => client.delete(`/comments/${id}`),
  approve: (id) => client.put(`/comments/${id}/approve`),
}
