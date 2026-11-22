import type { Browser, Page } from '@playwright/test'

export async function login(page: Page, username: 'anna' | 'jan') {
  await page.goto('/')
  await page.locator('#username').fill(username)
  await page.locator('#password').fill('demo')
  await page.locator('#kc-login').click()
  await page.waitForURL(url => url.origin === 'http://localhost:5173' && url.hash === '#/rezerwacja')
  await page.locator('#flow-rez .size').first().waitFor()
}

export async function loginAs(browser: Browser, username: 'anna' | 'jan', options: Parameters<Browser['newContext']>[0] = {}) {
  const context = await browser.newContext({ locale: 'pl-PL', timezoneId: 'Europe/Warsaw', ...options })
  const page = await context.newPage()
  const errors: string[] = []
  page.on('console', message => {
    if (message.type() === 'error') {
      errors.push(message.text())
    }
  })
  page.on('pageerror', error => errors.push(String(error)))
  await login(page, username)
  return { context, page, errors }
}
