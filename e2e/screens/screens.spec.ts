import { mkdirSync } from 'node:fs'
import { test } from '../fixtures'
import { loginAs } from '../login'

const dir = process.env.SCREENS_DIR ?? 'out/screens'

for (const colorScheme of ['light', 'dark'] as const) {
  for (const viewport of [{ width: 1440, height: 900 }, { width: 390, height: 844 }]) {
    test(`ekrany: ${colorScheme}, ${viewport.width} px`, async ({ browser }) => {
      mkdirSync(dir, { recursive: true })
      const { context, page } = await loginAs(browser, 'anna', { viewport, colorScheme })
      for (const route of ['rezerwacja', 'wysylka', 'odbior', 'moje']) {
        await page.evaluate(target => {
          location.hash = target
        }, `#/${route}`)
        await page.waitForTimeout(1500)
        await page.screenshot({ path: `${dir}/${route}-${viewport.width}-${colorScheme}.png` })
      }
      await context.close()
    })
  }
}
