import client from './client.js'

export const tagsApi = {
  list: () => client.get('/tags'),
  create: (data) => client.post('/tags', data),
  delete: (id) => client.delete(`/tags/${id}`),
  getPosts: (slug, params) => client.get(`/tags/${slug}/posts`, { params }),
}
