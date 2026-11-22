import { UserManager, WebStorageStateStore } from 'oidc-client-ts'

const authority = import.meta.env.VITE_KEYCLOAK_ISSUER ?? 'http://localhost:8081/realms/bagazomat'

const manager = new UserManager({
  authority,
  client_id: 'bagazomat-web',
  redirect_uri: new URL('/', window.location.origin).href,
  post_logout_redirect_uri: new URL('/', window.location.origin).href,
  response_type: 'code',
  scope: 'openid profile email',
  userStore: new WebStorageStateStore({ store: window.sessionStorage }),
  automaticSilentRenew: false,
})

export async function signIn(): Promise<string | null> {
  const query = new URLSearchParams(window.location.search)
  if (query.has('code') && query.has('state')) {
    await manager.signinRedirectCallback()
    window.history.replaceState(null, '', '/#/rezerwacja')
  }
  const user = await manager.getUser()
  if (user && !user.expired) {
    return user.access_token
  }
  await manager.signinRedirect({ state: window.location.hash })
  return null
}

export async function accessToken(): Promise<string | undefined> {
  const user = await manager.getUser()
  if (!user || user.expired) {
    await manager.signinRedirect({ state: window.location.hash })
    return undefined
  }
  return user.access_token
}

export function signOut() {
  return manager.signoutRedirect()
}
