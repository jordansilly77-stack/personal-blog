/**
 * 导航栏 Page Object
 */
export class NavbarPage {
  /** @param {import('@playwright/test').Page} page */
  constructor(page) {
    this.page = page
    this.logo = page.locator('.logo')
    this.navLinks = page.locator('.nav-links a')
    this.searchInput = page.locator('.search-input').first()
    this.searchForm = page.locator('.search-form')
    this.loginButton = page.locator('.user-area .btn-outline')
    this.registerButton = page.locator('.user-area .btn-primary')
    this.userMenu = page.locator('.user-menu')
    this.userName = page.locator('.user-menu .name')
    this.dropdown = page.locator('.dropdown')
    this.logoutButton = page.locator('.dropdown-item.danger')
    this.adminLink = page.locator('.dropdown-item', { hasText: '管理后台' })
    this.profileLink = page.locator('.dropdown-item', { hasText: '个人设置' })
  }

  /** 打开用户下拉菜单 */
  async openUserMenu() {
    await this.userMenu.click()
    await this.dropdown.waitFor({ state: 'visible' })
  }

  /** 通过导航栏搜索框提交搜索 */
  async search(keyword) {
    await this.searchInput.fill(keyword)
    await this.searchForm.locator('input').press('Enter')
  }

  /** 执行登出 */
  async logout() {
    await this.openUserMenu()
    await this.logoutButton.click()
  }
}
