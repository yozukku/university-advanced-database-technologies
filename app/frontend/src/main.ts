import '@fontsource-variable/hanken-grotesk'
import * as maplibregl from 'maplibre-gl'
import qrcode from 'qrcode-generator'
import './styles.css'
import { api } from './api'
import { signIn, signOut } from './auth'
import { start } from './kwit.js'

Object.assign(window, { maplibregl, qrcode, __mapLib: 'ok' })

async function boot() {
  if (!(await signIn())) {
    return
  }
  const [me, tariffs, lockers] = await Promise.all([
    api.me(),
    api.tariffs(),
    api.lockermats(Date.now(), Date.now() + 3 * 3600000),
  ])
  await start({ api, me, tariffs, lockers, logout: signOut })
}

void boot().catch(error => {
  const message = document.createElement('p')
  message.setAttribute('role', 'alert')
  message.style.cssText = 'margin:2rem 1rem;font:16px/1.5 system-ui'
  message.textContent = `Nie udało się uruchomić aplikacji: ${error instanceof Error ? error.message : String(error)}. Odśwież stronę.`
  document.body.replaceChildren(message)
})
