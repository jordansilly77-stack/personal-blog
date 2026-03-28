/**
 * 首页 Page Object
 */
export class HomePage {
  /** @param {import('@playwright/test').Page} page */
  constructor(page) {
    this.page = page
    this.postCards = page.locator('.post-card')
    this.tagCloud = page.locator('.tag-cloud')
    this.emptyState = page.locator('.empty-state, [class*="empty"]')
    this.pagination = page.locator('.pagination')
  }

  async goto() {
    await this.page.goto('/')
  }

  /** 获取文章卡片数量 */
  async getPostCount() {
    return await this.postCards.count()
  }

  /** 点击第 n 篇文章的标题链接 */
  async clickPost(index = 0) {
    await this.postCards.nth(index).locator('.title-link').click()
  }

  /** 获取第 n 篇文章的标题文字 */
  async getPostTitle(index = 0) {
    return await this.postCards.nth(index).locator('.title').textContent()
  }
}
