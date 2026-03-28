/**
 * axios 实例：统一 baseURL、请求拦截（注入 token）、响应拦截（解包数据 / 统一报错）。
 */
import axios from 'axios'

const client = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

// 请求拦截：自动注入 Authorization 头
client.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截：解包 {code, data, message}，401 自动清除 token
client.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      // 触发一个全局事件，让 auth store 感知
      window.dispatchEvent(new Event('auth:logout'))
    }
    return Promise.reject(error)
  },
)

export default client
