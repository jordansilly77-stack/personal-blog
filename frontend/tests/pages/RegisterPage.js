/**
 * 注册页 Page Object
 */
export class RegisterPage {
  /** @param {import('@playwright/test').Page} page */
  constructor(page) {
    this.page = page
    this.usernameInput = page.locator('#username')
    this.emailInput = page.locator('#email')
    this.passwordInput = page.locator('#password')
    this.submitButton = page.locator('button[type="submit"]')
    this.errorAlert = page.locator('.alert-error')
    this.loginLink = page.locator('.switch-link a')
    this.title = page.locator('.auth-title')
  }

  async goto() {
    await this.page.goto('/register')
  }

  /**
   * 执行注册操作
   * @param {string} username
   * @param {string} email
   * @param {string} password
   */
  async register(username, email, password) {
    await this.usernameInput.fill(username)
    await this.emailInput.fill(email)
    await this.passwordInput.fill(password)
    await this.submitButton.click()
  }
}
