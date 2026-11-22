import { accessToken } from './auth'

const NETWORK_MESSAGE = 'Brak połączenia z serwerem. Sprawdź połączenie i spróbuj ponownie.'
const SESSION_MESSAGE = 'Sesja wygasła. Zaloguj się ponownie.'
const UNKNOWN_MESSAGE = 'Wystąpił nieoczekiwany błąd. Spróbuj ponownie później.'

export class ApiError extends Error {
  readonly status: number
  readonly code: string

  constructor(status: number, code: string, message: string) {
    super(message)
    this.status = status
    this.code = code
  }
}

type Method = 'GET' | 'POST'
type Point = { lat: number; lon: number }
type Millis = number

async function request<T>(path: string, method: Method = 'GET', body?: unknown): Promise<T> {
  const headers = new Headers({ Accept: 'application/json' })
  const token = await accessToken()
  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }
  if (body !== undefined) {
    headers.set('Content-Type', 'application/json')
  }
  let response: Response
  try {
    response = await fetch(path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) })
  } catch {
    throw new ApiError(0, 'NETWORK', NETWORK_MESSAGE)
  }
  if (!response.ok) {
    throw await toApiError(response)
  }
  if (response.status === 204) {
    return undefined as T
  }
  return (await response.json()) as T
}

async function toApiError(response: Response) {
  if (response.status === 401) {
    return new ApiError(401, 'UNAUTHORIZED', SESSION_MESSAGE)
  }
  const body = await response.json().catch(() => null)
  if (typeof body?.code === 'string' && typeof body?.message === 'string') {
    return new ApiError(response.status, body.code, body.message)
  }
  return new ApiError(response.status, 'UNKNOWN', UNKNOWN_MESSAGE)
}

const iso = (t: Millis) => new Date(t).toISOString()

export const api = {
  me: () => request<unknown>('/api/me'),
  tariffs: () => request<unknown[]>('/api/tariffs'),
  lockermats: (from: Millis, to: Millis, near?: Point) => {
    const query = new URLSearchParams({ from: iso(from), to: iso(to) })
    if (near) {
      query.set('lat', String(near.lat))
      query.set('lng', String(near.lon))
    }
    return request<unknown[]>(`/api/lockermats?${query}`)
  },
  orders: () => request<unknown[]>('/api/orders'),
  outgoing: () => request<unknown[]>('/api/shipments/outgoing'),
  incoming: () => request<unknown[]>('/api/shipments/incoming'),
  codes: (orderId: number) => request<unknown[]>(`/api/orders/${orderId}/codes`),
  recipientCodes: (orderId: number) => request<unknown[]>(`/api/shipments/incoming/${orderId}/codes`),
  book: (lockermatId: number, size: string, from: Millis, to: Millis) =>
    request<unknown>('/api/orders', 'POST', { lockermatId, size, from: iso(from), to: iso(to) }),
  send: (originLockermatId: number, destinationLockermatId: number, size: string, recipientName: string, recipientPhone: string) =>
    request<unknown>('/api/shipments', 'POST', { originLockermatId, destinationLockermatId, size, recipientName, recipientPhone }),
  pay: (orderId: number, result: 'SUCCESS' | 'FAILURE') => request<unknown>(`/api/orders/${orderId}/payments`, 'POST', { result }),
  cancel: (orderId: number) => request<unknown>(`/api/orders/${orderId}/cancel`, 'POST'),
  open: (reservationId: number, intent: 'HANDOVER' | 'ACCESS') => request<unknown>(`/api/reservations/${reservationId}/open`, 'POST', { intent }),
  extensions: (orderId: number) => request<unknown[]>(`/api/orders/${orderId}/extensions`),
  extend: (orderId: number, days: number) => request<unknown>(`/api/orders/${orderId}/extensions`, 'POST', { days, result: 'SUCCESS' }),
  advance: (orderId: number) => request<unknown>(`/api/dev/shipments/${orderId}/advance`, 'POST'),
  simulate: () => request<unknown>('/api/dev/shipments', 'POST'),
  reset: () => request<unknown>('/api/dev/reset', 'POST'),
}
