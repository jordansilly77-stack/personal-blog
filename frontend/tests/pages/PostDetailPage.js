/**
 * 文章详情页 Page Object
 */
export class PostDetailPage {
  /** @param {import('@playwright/test').Page} page */
  constructor(page) {
    this.page = page
    this.title = page.locator('.post-title')
    this.markdownBody = page.locator('.markdown-body')
    this.commentsSection = page.locator('.comments-section')
    this.commentTextarea = page.locator('.comment-textarea')
    this.submitCommentButton = page.locator('.form-actions .btn-primary')
    this.commentList = page.locator('.comment-list')
    this.loginHint = page.locator('.login-hint')
    this.emptyState = page.locator('.empty-state, [class*="empty"]')
  }

  /** 导航到指定文章详情 */
  async goto(slug) {
    await this.page.goto(`/posts/${slug}`)
  }

  /** 发表评论 */
  async submitComment(content) {
    await this.commentTextarea.fill(content)
    await this.submitCommentButton.click()
  }
}
