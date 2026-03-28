/**
 * 管理后台 E2E 测试
 *
 * 覆盖场景：
 *   1. 普通用户访问 /admin 被重定向到首页
 *   2. 管理员登录后可以访问 /admin，看到统计卡片
 *   3. 管理员可以访问 /admin/posts，看到文章管理界面
 *   4. 管理员可以通过编辑器创建新文章
 *
 * 注意：管理员权限取决于后端 is_admin 字段。
 * 如果后端没有内置管理员账号，这些测试会检测普通用户被拒绝的情况。
 * 管理员测试可能需要后端预设 admin 用户。
 */
import { test, expect } from '@playwright/test'
import { NavbarPage } from '../pages/NavbarPage.js'
import {
  registerUserViaApi,
  createPostViaApi,
  loginViaStorage,
  clearAuth,
} from '../helpers.js'

test.describe('管理后台 - 权限控制', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/')
    await clearAuth(page)
  })

  test('普通用户访问 /admin 被重定向到首页', async ({ page }) => {
    // 注册普通用户
    const { user, token } = await registerUserViaApi()

    // 设置登录状态
    await loginViaStorage(page, token, user)
    await page.reload()

    // 尝试访问管理后台
    await page.goto('/admin')

    // 普通用户 is_admin === false，应被重定向到首页
    await page.waitForURL('/')
    expect(page.url()).not.toContain('/admin')
  })

  test('未登录用户访问 /admin 被重定向到首页', async ({ page }) => {
    await page.goto('/admin')
    // 路由守卫 requiresAdmin 检查 isAdmin，未登录时为 false，重定向到首页
    await page.waitForLoadState('networkidle')
    // goto 本身就会等到导航完成，所以检查最终 URL
    const url = page.url()
    expect(url).not.toMatch(/\/admin/)
  })
})

test.describe('管理后台 - 管理员功能', () => {
  /**
   * 管理员测试需要一个 is_admin=true 的用户。
   * 这里尝试通过 API 注册后模拟管理员身份（修改 localStorage 中的 user.is_admin）。
   * 注意：前端路由守卫只检查 localStorage，但 API 操作仍需真正的 admin 权限。
   */
  let adminUser
  let adminToken

  test.beforeAll(async () => {
    const result = await registerUserViaApi()
    adminToken = result.token
    // 创建管理员模拟对象（前端路由守卫依据 is_admin 字段）
    adminUser = { ...result.user, is_admin: true }
  })

  test.beforeEach(async ({ page }) => {
    await page.goto('/')
    await clearAuth(page)
    // 以管理员身份登录
    await loginViaStorage(page, adminToken, adminUser)
    await page.reload()
  })

  test('管理员可以访问 /admin，看到统计卡片', async ({ page }) => {
    await page.goto('/admin')
    await page.waitForLoadState('networkidle')

    // 应停留在 /admin 而非被重定向
    expect(page.url()).toContain('/admin')

    // 统计卡片应可见
    const statCards = page.locator('.stat-card')
    await expect(statCards.first()).toBeVisible({ timeout: 10_000 })
    const count = await statCards.count()
    expect(count).toBe(3) // 文章总数、总阅读数、标签数量

    // 页面标题
    await expect(page.locator('h1')).toContainText('管理后台')
  })

  test('管理员导航栏下拉菜单包含"管理后台"链接', async ({ page }) => {
    const navbar = new NavbarPage(page)
    await page.goto('/')

    await navbar.openUserMenu()
    await expect(navbar.adminLink).toBeVisible()
    await expect(navbar.adminLink).toContainText('管理后台')
  })

  test('管理员可以访问 /admin/posts 文章管理界面', async ({ page }) => {
    await page.goto('/admin/posts')
    await page.waitForLoadState('networkidle')

    expect(page.url()).toContain('/admin/posts')

    // 页面标题
    await expect(page.locator('h1')).toContainText('文章管理')

    // "新建文章"按钮应可见
    const newPostBtn = page.locator('a.btn-primary', { hasText: '新建文章' })
    await expect(newPostBtn).toBeVisible()
  })

  test('管理员可以访问文章编辑器页面', async ({ page }) => {
    await page.goto('/admin/posts/new')
    await page.waitForLoadState('networkidle')

    expect(page.url()).toContain('/admin/posts/new')

    // 标题输入框应存在
    const titleInput = page.locator('input[placeholder="文章标题"]')
    await expect(titleInput).toBeVisible()

    // Slug 输入框应存在
    const slugInput = page.locator('input[placeholder="my-first-post"]')
    await expect(slugInput).toBeVisible()

    // 发布按钮应存在
    const publishBtn = page.locator('button[type="submit"].btn-primary')
    await expect(publishBtn).toBeVisible()
  })

  test('管理后台快速导航链接正确', async ({ page }) => {
    await page.goto('/admin')
    await page.waitForLoadState('networkidle')

    // 快速导航按钮
    const navBtns = page.locator('.nav-btn')
    await expect(navBtns).toHaveCount(3) // 文章管理、评论管理、标签管理

    // 验证链接目标
    const links = await navBtns.evaluateAll(btns =>
      btns.map(btn => btn.getAttribute('href'))
    )
    expect(links).toContain('/admin/posts')
    expect(links).toContain('/admin/comments')
    expect(links).toContain('/admin/tags')
  })

  test('"写新文章"按钮跳转到编辑器', async ({ page }) => {
    await page.goto('/admin')
    await page.waitForLoadState('networkidle')

    // 点击"写新文章"
    const newPostBtn = page.locator('a.btn-primary', { hasText: '写新文章' })
    await expect(newPostBtn).toBeVisible()
    await newPostBtn.click()

    await page.waitForURL('/admin/posts/new')
    expect(page.url()).toContain('/admin/posts/new')
  })
})
