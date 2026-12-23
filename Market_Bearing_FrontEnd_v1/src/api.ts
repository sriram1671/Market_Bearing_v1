import type { Board, CompareResult, Place, Rates, RoleHit } from './types'
import { placeBody } from './format'

async function read<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
  })
  if (!response.ok) {
    const text = await response.text()
    try {
      const body = JSON.parse(text) as { message?: string }
      if (body.message) throw new Error(body.message)
    } catch (error) {
      if (error instanceof Error && error.message !== text) throw error
    }
    throw new Error(text || `Request failed (${response.status})`)
  }
  return response.json() as Promise<T>
}

export function searchRoles(q: string) {
  return read<{ roles: RoleHit[] }>(`/api/v1/market/roles?q=${encodeURIComponent(q)}`)
}

export function searchSkills(q: string) {
  return read<{ skills: { name: string }[] }>(`/api/v1/market/skills?q=${encodeURIComponent(q)}`)
}

export function searchLocations(q: string) {
  return read<{ locations: Place[] }>(`/api/v1/market/locations?q=${encodeURIComponent(q)}`)
}

export function matchRoles(skills: string[]) {
  return read<{ roles: RoleHit[] }>('/api/v1/market/roles/match', {
    method: 'POST',
    body: JSON.stringify({ skills }),
  })
}

export function loadBoard(roleId: string, rank: string) {
  return read<Board>(`/api/v1/market/board?role_id=${encodeURIComponent(roleId)}&rank=${encodeURIComponent(rank)}`)
}

export function loadRates(roleId: string, locations: Place[], focusId: string, seniority: string) {
  return read<Rates>('/api/v1/market/rates', {
    method: 'POST',
    body: JSON.stringify({
      role_id: roleId,
      locations: locations.map(placeBody),
      focus_location_id: focusId,
      seniority,
    }),
  })
}

export function loadCompare(roleId: string, locations: Place[], seniority: string) {
  return read<CompareResult>('/api/v1/market/compare', {
    method: 'POST',
    body: JSON.stringify({
      role_id: roleId,
      locations: locations.map(placeBody),
      seniority,
    }),
  })
}
