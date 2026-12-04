import type { Page } from '@playwright/test'
import { expect, test } from '../fixtures'
import { loginAs } from '../login'

async function go(page: Page, hash: string) {
  await page.evaluate(target => {
    location.hash = target
  }, hash)
  await page.waitForTimeout(500)
}

async function choose(page: Page, label: string) {
  await page.evaluate(() => {
    document.getElementById('toast')!.hidden = true
  })
  await page.locator('#dlg[open] button', { hasText: label }).first().click()
  await expect(page.locator('#dlg')).toBeHidden()
}

async function pickLocker(page: Page, picker: string, query: string) {
  await page.locator(`#${picker}-btn`).click()
  await page.locator(`#${picker}-pop [data-p=q]`).fill(query)
  await page.locator(`#${picker}-pop .loc-opt`).first().click()
}

async function payFlow(page: Page, flow: 'rez' | 'wys') {
  await page.locator(`#flow-${flow} form[data-pane=form] button[type=submit]`).click()
  await page.locator(`#flow-${flow} [data-pay]`).click()
  const code = page.locator(`#flow-${flow} [data-pane=done] .code .sr-only`)
  await expect(code).toHaveText(/^\d( \d){5}$/)
  return page.locator(`#flow-${flow} [data-pane=done] a[href^="#/moje/"]`).getAttribute('href')
}

test('przechowanie: płatność, kod, otwarcie, wyjęcie rzeczy, przedłużenie i odbiór', async ({ browser }) => {
  const { context, page, errors } = await loginAs(browser, 'anna', { viewport: { width: 1440, height: 900 } })
  const href = await payFlow(page, 'rez')
  await go(page, href!)
  const pill = page.locator('.md-detail .pill')
  await expect(pill).toHaveText('zarezerwowana')

  await page.locator('.md-detail [data-act=open]').click()
  await choose(page, 'Otwórz skrytkę')
  await expect(page.locator('#toast')).toContainText('Włóż bagaż')
  await expect(pill).toHaveText('bagaż w skrytce')

  await page.locator('.md-detail [data-act=open]').click()
  await choose(page, 'Tylko coś wyjmuję')
  await expect(page.locator('#toast')).toContainText('kod działa dalej')
  await expect(pill).toHaveText('bagaż w skrytce')

  const until = await page.locator('.md-detail .dt-until').innerText()
  await page.locator('.md-detail [data-act=ext]').click()
  await page.locator('.md-detail form.ext [data-ext-go]').click()
  await expect(page.locator('#toast')).toContainText('Przedłużono')
  await expect(page.locator('.md-detail .dt-until')).not.toHaveText(until)

  await page.locator('.md-detail [data-act=open]').click()
  await choose(page, 'Odbieram bagaż')
  await expect(page.locator('#toast')).toContainText('Przechowywanie zakończone')
  await expect(pill).toHaveText('zakończona')
  expect(errors).toEqual([])
  await context.close()
})

test('odmowa banku zostawia zamówienie do ponownej płatności', async ({ browser }) => {
  const { context, page } = await loginAs(browser, 'anna', { viewport: { width: 1440, height: 900 } })
  await page.locator('#flow-rez form[data-pane=form] button[type=submit]').click()
  await page.locator('#flow-rez [data-pane=pay] input[value=blik]').check({ force: true })
  await page.locator('#rez-blik').fill('000000')
  await page.locator('#flow-rez [data-pay]').click()
  await expect(page.locator('#flow-rez [data-alert]')).toContainText('Bank odrzucił płatność')
  await page.locator('#rez-blik').fill('123456')
  await page.locator('#flow-rez [data-pay]').click()
  await expect(page.locator('#flow-rez [data-pane=done] .code .sr-only')).toHaveText(/^\d( \d){5}$/)
  await context.close()
})

test('ostrzega, gdy termin wypada poza godzinami otwarcia', async ({ browser }) => {
  const { context, page } = await loginAs(browser, 'anna', { viewport: { width: 1440, height: 900 } })
  await pickLocker(page, 'rez-loc', 'Rynek Główny')
  await page.locator('#flow-rez [data-act=custom]').click()
  await page.locator('#rez-custom [data-w=sd]').selectOption('1')
  await page.locator('#rez-custom [data-w=st]').selectOption('1380')
  const error = page.locator('#flow-rez [data-err=time]')
  await expect(error).toContainText('czynna 09:00–22:00')
  await error.locator('.btn-fix').first().click()
  await expect(error).toHaveText('')
  await context.close()
})

test('wysyłka trafia do zakładki Do odbioru odbiorcy', async ({ browser }) => {
  const anna = await loginAs(browser, 'anna', { viewport: { width: 1440, height: 900 } })
  await go(anna.page, '#/wysylka')
  await pickLocker(anna.page, 'wys-to', 'Pałac Kultury')
  await anna.page.locator('#wys-name').fill('Jan Nowak')
  await anna.page.locator('#wys-phone').fill('500100300')
  const href = await payFlow(anna.page, 'wys')
  await go(anna.page, href!)
  await anna.page.locator('.md-detail [data-act=open]').click()
  await choose(anna.page, 'Otwórz i nadaj')
  await expect(anna.page.locator('.md-detail .pill')).toHaveText('nadana')
  await anna.page.locator('.md-detail [data-act=demo]').click()
  await expect(anna.page.locator('.md-detail .pill')).toHaveText('w drodze')
  await anna.page.locator('.md-detail [data-act=demo]').click()
  await expect(anna.page.locator('.md-detail .pill')).toHaveText('w automacie')

  const jan = await loginAs(browser, 'jan', { viewport: { width: 1440, height: 900 } })
  await go(jan.page, '#/odbior')
  await expect(jan.page.locator('.md-detail .code .sr-only')).toHaveText(/^\d( \d){5}$/)
  await jan.page.locator('.md-detail [data-act=open]').click()
  await choose(jan.page, 'Otwórz i odbierz')
  await expect(jan.page.locator('#toast')).toContainText('Paczka odebrana')
  await go(anna.page, '#/moje')
  await go(anna.page, href!)
  await expect(anna.page.locator('.md-detail .pill')).toHaveText('odebrana')
  expect([...anna.errors, ...jan.errors]).toEqual([])
  await anna.context.close()
  await jan.context.close()
})

for (const colorScheme of ['light', 'dark'] as const) {
  for (const viewport of [{ width: 1440, height: 900 }, { width: 390, height: 844 }]) {
    test(`cztery sekcje bez błędów konsoli: ${colorScheme}, ${viewport.width} px`, async ({ browser }) => {
      const { context, page, errors } = await loginAs(browser, 'anna', { viewport, colorScheme })
      await expect(page.locator('html')).toHaveAttribute('data-theme', colorScheme)
      for (const [route, heading] of [['rezerwacja', '#flow-rez h1'], ['wysylka', '#flow-wys h1'], ['odbior', '#view-odbior h1'], ['moje', '#view-moje h1']]) {
        await go(page, `#/${route}`)
        await expect(page.locator(heading).first()).toBeVisible()
      }
      expect(errors).toEqual([])
      await context.close()
    })
  }
}
