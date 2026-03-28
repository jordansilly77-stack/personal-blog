import client from './client.js'

export const authApi = {
  register: (data) => client.post('/auth/register', data),
  login: (data) => client.post('/auth/login', data),
  refreshToken: () => client.post('/auth/refresh'),
  getMe: () => client.get('/auth/me'),
}
