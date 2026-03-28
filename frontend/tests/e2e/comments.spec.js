/**
 * 评论功能 E2E 测试
 *
 * 覆盖场景：
 *   1. 未登录时评论区显示"登录后才能发表评论"提示
 *   2. 登录后可以发表评论，评论出现在列表中
 */
import { test, expect } from '@playwright/test'
import { PostDetailPage } from '../pages/PostDetailPage.js'
import {
  registerUserViaApi,
  createPostViaApi,
  loginViaStorage,
  clearAuth,
} from '../helpers.js'

test.describe('评论功能', () => {
  /** @type {string} */
  let postSlug
  /** @type {{ user: object, token: string, credentials: object }} */
  let auth

  test.beforeAll(async () => {
    // 创建用户和文章作为评论目标
    auth = await registerUserViaApi()
    const post = await createPostViaApi(auth.token, {
      title: 'E2E评论测试文章',
      slug: `e2e-comment-${Date.now()}`,
      content: '# 评论测试\n\n请在下方发表评论。',
    })
    postSlug = post.slug
  })

  test.beforeEach(async ({ page }) => {
    await page.goto('/')
    await clearAuth(page)
  })

  test('未登录时显示"登录后才能发表评论"提示', async ({ page }) => {
    const detail = new PostDetailPage(page)
    await detail.goto(postSlug)
    await page.waitForLoadState('networkidle')

    // 评论区可见
    await expect(detail.commentsSection).toBeVisible()

    // 应显示登录提示
    await expect(detail.loginHint).toBeVisible()
    await expect(detail.loginHint).toContainText('登录')

    // 不应显示评论输入框
    await expect(detail.commentTextarea).not.toBeVisible()
  })

  test('登录后可以发表评论', async ({ page }) => {
    const detail = new PostDetailPage(page)

    // 设置登录状态
    await loginViaStorage(page, auth.token, auth.user)
    await detail.goto(postSlug)
    await page.waitForLoadState('networkidle')

    // 评论输入框应可见
    await expect(detail.commentTextarea).toBeVisible()
    await expect(detail.submitCommentButton).toBeVisible()

    // 发表评论
    const commentText = `E2E 测试评论 ${Date.now()}`
    await detail.submitComment(commentText)

    // 等待评论出现在列表中
    await page.waitForSelector('.comment-list', { timeout: 10_000 })
    const commentList = detail.commentList
    await expect(commentList).toContainText(commentText)
  })

  test('发表评论后输入框被清空', async ({ page }) => {
    const detail = new PostDetailPage(page)

    // 设置登录状态
    await loginViaStorage(page, auth.token, auth.user)
    await detail.goto(postSlug)
    await page.waitForLoadState('networkidle')

    // 发表评论
    const commentText = `清空测试 ${Date.now()}`
    await detail.submitComment(commentText)

    // 等待评论出现
    await expect(detail.commentList).toContainText(commentText)

    // 输入框应被清空
    await expect(detail.commentTextarea).toHaveValue('')
  })

  test('评论列表中显示评论者用户名', async ({ page }) => {
    const detail = new PostDetailPage(page)

    // 设置登录状态
    await loginViaStorage(page, auth.token, auth.user)
    await detail.goto(postSlug)
    await page.waitForLoadState('networkidle')

    // 发表评论
    const commentText = `用户名测试 ${Date.now()}`
    await detail.submitComment(commentText)

    // 等待评论出现
    await expect(detail.commentList).toContainText(commentText)

    // 评论中应包含用户名
    await expect(detail.commentList).toContainText(auth.user.username)
  })
})
