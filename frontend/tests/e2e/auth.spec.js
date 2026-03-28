/**
 * 认证相关 E2E 测试
 *
 * 覆盖场景：
 *   1. 首页正常渲染
 *   2. 未登录访问 /profile 重定向到 /login
 *   3. 注册成功后自动登录
 *   4. 登录失败显示错误信息
 *   5. 已登录用户访问 /login 重定向到首页
 *   6. 登出后回到未登录状态
 */
import { test, expect } from '@playwright/test'
import { NavbarPage } from '../pages/NavbarPage.js'
import { LoginPage } from '../pages/LoginPage.js'
import { RegisterPage } from '../pages/RegisterPage.js'
import { generateUser, registerUserViaApi, loginViaStorage, clearAuth } from '../helpers.js'

test.describe('认证流程', () => {
  test.beforeEach(async ({ page }) => {
    // 每个测试前清除登录状态
    await page.goto('/')
    await clearAuth(page)
  })

  test('首页正常渲染，展示导航栏和主要内容区', async ({ page }) => {
    await page.goto('/')
    const navbar = new NavbarPage(page)

    // 导航栏可见
    await expect(navbar.logo).toBeVisible()
    await expect(navbar.logo).toContainText('我的博客')

    // 导航链接存在
    await expect(navbar.navLinks).toHaveCount(3) // 首页、标签、关于

    // 搜索框可见
    await expect(navbar.searchInput).toBeVisible()

    // 未登录时显示登录/注册按钮
    await expect(navbar.loginButton).toBeVisible()
    await expect(navbar.registerButton).toBeVisible()
  })

  test('未登录用户访问 /profile 被重定向到 /login', async ({ page }) => {
    await page.goto('/profile')
    await page.waitForURL(/\/login/)
    expect(page.url()).toContain('/login')
    // 应包含 redirect 参数
    expect(page.url()).toContain('redirect')
  })

  test('用户注册成功后自动登录并看到用户名', async ({ page }) => {
    const registerPage = new RegisterPage(page)
    const navbar = new NavbarPage(page)
    const user = generateUser()

    await registerPage.goto()
    await expect(registerPage.title).toContainText('创建账号')

    // 填写注册表单
    await registerPage.register(user.username, user.email, user.password)

    // 注册成功后应跳转到首页（等待 API 响应 + 路由跳转）
    await page.waitForURL('/', { timeout: 15_000 })

    // 刷新页面确认持久化
    await page.reload()
    await page.waitForLoadState('networkidle')

    // 导航栏应显示用户名
    await expect(navbar.userMenu).toBeVisible()
    await expect(navbar.userName).toContainText(user.username)

    // 登录/注册按钮不应再显示
    await expect(navbar.loginButton).not.toBeVisible()
  })

  test('登录失败显示错误信息', async ({ page }) => {
    const loginPage = new LoginPage(page)

    await loginPage.goto()
    await expect(loginPage.title).toContainText('欢迎回来')

    // 使用错误凭据登录
    await loginPage.login('nonexistent@e2e.local', 'wrongpassword123')

    // 应显示错误提示
    await expect(loginPage.errorAlert).toBeVisible()
    // 应该仍停留在登录页
    expect(page.url()).toContain('/login')
  })

  test('已登录用户访问 /login 被重定向到首页', async ({ page }) => {
    // 先通过 API 注册并获取 token
    const { user, token } = await registerUserViaApi()

    // 写入 localStorage 模拟登录状态
    await page.goto('/')
    await loginViaStorage(page, token, user)
    await page.reload()

    // 已登录状态下访问 /login 应被重定向
    await page.goto('/login')
    await page.waitForURL('/')
    expect(page.url()).not.toContain('/login')
  })

  test('登出后返回未登录状态', async ({ page }) => {
    const navbar = new NavbarPage(page)

    // 先通过 API 注册并获取 token
    const { user, token } = await registerUserViaApi()

    // 设置登录状态
    await page.goto('/')
    await loginViaStorage(page, token, user)
    await page.reload()
    await expect(navbar.userMenu).toBeVisible()

    // 执行登出
    await navbar.logout()

    // 应回到未登录状态
    await expect(navbar.loginButton).toBeVisible()
    await expect(navbar.registerButton).toBeVisible()
    await expect(navbar.userMenu).not.toBeVisible()

    // URL 应在首页
    await expect(page).toHaveURL('/')
  })

  test('登录页和注册页可以互相跳转', async ({ page }) => {
    const loginPage = new LoginPage(page)
    const registerPage = new RegisterPage(page)

    // 从登录页跳到注册页
    await loginPage.goto()
    await loginPage.registerLink.click()
    await page.waitForURL('/register')
    await expect(registerPage.title).toContainText('创建账号')

    // 从注册页跳到登录页
    await registerPage.loginLink.click()
    await page.waitForURL('/login')
    await expect(loginPage.title).toContainText('欢迎回来')
  })
})
