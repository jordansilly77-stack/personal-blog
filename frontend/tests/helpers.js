/**
 * E2E 测试辅助函数
 *
 * 提供注册、登录、创建测试数据等共用操作，
 * 所有数据通过 API 创建，不依赖数据库预置。
 */

const API_BASE = 'http://127.0.0.1:8000/api'

/**
 * 生成唯一的测试用户信息
 * @returns {{ username: string, email: string, password: string }}
 */
export function generateUser() {
  const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6)
  return {
    username: `testuser_${id}`,
    email: `test_${id}@example.com`,
    password: 'Test@12345678',
  }
}

/**
 * 通过 API 注册用户并获取 token
 * @param {object} [userData] - 可选的用户数据，缺省则自动生成
 * @returns {Promise<{ user: object, token: string, credentials: object }>}
 */
export async function registerUserViaApi(userData) {
  const credentials = userData || generateUser()

  // 注册
  const regRes = await fetch(`${API_BASE}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(credentials),
  })
  if (!regRes.ok) {
    const body = await regRes.text()
    throw new Error(`注册失败 (${regRes.status}): ${body}`)
  }

  // 登录获取 token
  const loginRes = await fetch(`${API_BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email: credentials.email, password: credentials.password }),
  })
  if (!loginRes.ok) {
    const body = await loginRes.text()
    throw new Error(`登录失败 (${loginRes.status}): ${body}`)
  }

  const loginData = await loginRes.json()
  return {
    user: loginData.data.user,
    token: loginData.data.access_token,
    credentials,
  }
}

/**
 * 通过 API 创建一篇已发布文章
 * @param {string} token - JWT token
 * @param {object} [overrides] - 可选的字段覆盖
 * @returns {Promise<object>} 创建好的文章对象
 */
export async function createPostViaApi(token, overrides = {}) {
  const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6)
  const payload = {
    title: `测试文章 ${id}`,
    slug: `test-post-${id}`,
    content: `# 测试标题\n\n这是一篇 E2E 测试生成的文章。\n\n## 二级标题\n\n正文内容。`,
    summary: '这是文章摘要',
    status: 'published',
    tag_ids: [],
    ...overrides,
  }

  const res = await fetch(`${API_BASE}/posts`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
    },
    body: JSON.stringify(payload),
  })
  if (!res.ok) {
    const body = await res.text()
    throw new Error(`创建文章失败 (${res.status}): ${body}`)
  }

  const data = await res.json()
  return data.data
}

/**
 * 通过 API 创建标签
 * @param {string} token - JWT token
 * @param {string} [name] - 标签名称
 * @returns {Promise<object>}
 */
export async function createTagViaApi(token, name) {
  const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6)
  const tagName = name || `标签_${id}`

  const res = await fetch(`${API_BASE}/tags`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
    },
    body: JSON.stringify({ name: tagName }),
  })
  if (!res.ok) {
    const body = await res.text()
    throw new Error(`创建标签失败 (${res.status}): ${body}`)
  }

  const data = await res.json()
  return data.data
}

/**
 * 在浏览器中设置登录状态（写入 localStorage）
 * @param {import('@playwright/test').Page} page
 * @param {string} token
 * @param {object} user
 */
export async function loginViaStorage(page, token, user) {
  await page.evaluate(({ token, user }) => {
    localStorage.setItem('access_token', token)
    localStorage.setItem('user', JSON.stringify(user))
  }, { token, user })
}

/**
 * 清除浏览器登录状态
 * @param {import('@playwright/test').Page} page
 */
export async function clearAuth(page) {
  await page.evaluate(() => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
  })
}
