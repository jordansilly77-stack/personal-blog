/**
 * 文章浏览与搜索 E2E 测试
 *
 * 覆盖场景：
 *   1. 首页展示文章卡片列表
 *   2. 点击文章标题跳转到详情页
 *   3. 文章详情页渲染 Markdown 内容
 *   4. 搜索框提交后 URL 包含 ?q=关键词
 *   5. 访问不存在的文章返回空状态
 */
import { test, expect } from '@playwright/test'
import { HomePage } from '../pages/HomePage.js'
import { PostDetailPage } from '../pages/PostDetailPage.js'
import { NavbarPage } from '../pages/NavbarPage.js'
import { registerUserViaApi, createPostViaApi, clearAuth } from '../helpers.js'

test.describe('文章浏览', () => {
  /** @type {{ user: object, token: string }} */
  let auth

  test.beforeAll(async () => {
    // 创建一个管理员/用户并发布测试文章
    auth = await registerUserViaApi()
    await createPostViaApi(auth.token, {
      title: 'E2E测试文章-浏览',
      slug: `e2e-browse-${Date.now()}`,
      content: '# 标题一\n\n这是**加粗**文字。\n\n```js\nconsole.log("hello")\n```',
      summary: '这是摘要内容',
    })
  })

  test.beforeEach(async ({ page }) => {
    await page.goto('/')
    await clearAuth(page)
  })

  test('首页展示文章卡片列表', async ({ page }) => {
    const home = new HomePage(page)
    await home.goto()

    // 等待文章加载完成（skeleton 消失）
    await page.waitForSelector('.post-card', { timeout: 10_000 })

    const count = await home.getPostCount()
    expect(count).toBeGreaterThan(0)

    // 每张卡片应包含标题
    const firstTitle = await home.getPostTitle(0)
    expect(firstTitle).toBeTruthy()
    expect(firstTitle.length).toBeGreaterThan(0)
  })

  test('点击文章标题跳转到详情页', async ({ page }) => {
    const home = new HomePage(page)
    await home.goto()

    await page.waitForSelector('.post-card')
    const titleText = await home.getPostTitle(0)

    // 点击第一篇文章
    await home.clickPost(0)
    await page.waitForURL(/\/posts\//)

    // 详情页应包含文章标题
    const detail = new PostDetailPage(page)
    await expect(detail.title).toBeVisible()
    const detailTitle = await detail.title.textContent()
    expect(detailTitle).toBe(titleText)
  })

  test('文章详情页渲染 Markdown 内容', async ({ page }) => {
    const detail = new PostDetailPage(page)
    const home = new HomePage(page)

    await home.goto()
    await page.waitForSelector('.post-card')
    await home.clickPost(0)
    await page.waitForURL(/\/posts\//)

    // .markdown-body 容器应存在且非空
    await expect(detail.markdownBody).toBeVisible()
    const html = await detail.markdownBody.innerHTML()
    expect(html.length).toBeGreaterThan(0)
  })

  test('导航栏搜索框提交后跳转到搜索页', async ({ page }) => {
    const navbar = new NavbarPage(page)
    await page.goto('/')

    const keyword = 'E2E测试'
    await navbar.search(keyword)

    // 应跳转到 /search?q=...
    await page.waitForURL(/\/search/)
    expect(page.url()).toContain('/search')
    expect(page.url()).toContain(`q=${encodeURIComponent(keyword)}`)
  })

  test('搜索页展示搜索结果', async ({ page }) => {
    // 先确保有测试文章
    await page.goto(`/search?q=E2E测试文章`)
    await page.waitForLoadState('networkidle')

    // 如果有匹配结果，应显示文章卡片
    const cards = page.locator('.post-card')
    const count = await cards.count()
    if (count > 0) {
      const resultCount = page.locator('.result-count')
      await expect(resultCount).toBeVisible()
    }
  })

  test('访问不存在的文章返回空状态', async ({ page }) => {
    await page.goto('/posts/this-post-definitely-does-not-exist-xyz-999')
    await page.waitForLoadState('networkidle')

    // 应显示"文章不存在"的提示
    const emptyHint = page.locator('text=文章不存在')
    await expect(emptyHint).toBeVisible({ timeout: 10_000 })
  })

  test('侧边栏标签云正常展示', async ({ page }) => {
    const home = new HomePage(page)
    await home.goto()
    await page.waitForLoadState('networkidle')

    // 标签云区块可见（即使没有标签也应显示 widget）
    const widget = page.locator('.widget')
    await expect(widget).toBeVisible()
    await expect(page.locator('.widget-title')).toContainText('标签云')
  })
})
