export function money(value: number | null | undefined, digits = 2): string {
  if (value == null || Number.isNaN(value)) return "—"
  return value.toLocaleString('en-US', { style: 'currency', currency: 'USD', minimumFractionDigits: digits, maximumFractionDigits: digits })
}

export function range(low: number | null | undefined, high: number | null | undefined): string {
  if (low == null || high == null) return "—"
  return `${money(low)}–${high.toFixed(2)}`
}

export function count(value: number | null | undefined): string {
  if (value == null) return "—"
  return value.toLocaleString('en-US')
}

export function placeBody(place: { id: string; name: string; level: string; country: string; state: string | null; metro: string | null; iso: string | null; city_token: string | null }) {
  return {
    id: place.id,
    name: place.name,
    level: place.level,
    country: place.country,
    state: place.state,
    metro: place.metro,
    iso: place.iso,
    city_token: place.city_token,
  }
}
