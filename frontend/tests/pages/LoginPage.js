/**
 * 登录页 Page Object
 */
export class LoginPage {
  /** @param {import('@playwright/test').Page} page */
  constructor(page) {
    this.page = page
    this.emailInput = page.locator('#email')
    this.passwordInput = page.locator('#password')
    this.submitButton = page.locator('button[type="submit"]')
    this.errorAlert = page.locator('.alert-error')
    this.registerLink = page.locator('.switch-link a')
    this.title = page.locator('.auth-title')
  }

  async goto() {
    await this.page.goto('/login')
  }

  /**
   * 执行登录操作
   * @param {string} email
   * @param {string} password
   */
  async login(email, password) {
    await this.emailInput.fill(email)
    await this.passwordInput.fill(password)
    await this.submitButton.click()
  }
}
