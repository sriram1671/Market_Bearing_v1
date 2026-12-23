export type LocationLevel = 'country' | 'state' | 'metro'

export type Place = {
  id: string
  name: string
  level: LocationLevel
  country: string
  state: string | null
  metro: string | null
  iso: string | null
  city_token: string | null
  subtitle: string
  lat?: number
  lon?: number
}

export type SkillScore = { name: string; percent: number }

export type RoleHit = {
  id: string
  label: string
  onet?: string
  score?: number
  skills?: SkillScore[]
}

export type Evidence = {
  definitions: Record<string, string>
  sql: string[]
  snapshots: string[]
  duration_ms: number
  row_count: number
  data_source: string
  caveats: string[]
}

export type TopLocation = {
  id: string
  name: string
  region: string
  rate: number
  ratio: string
  supply: number
}

export type MapPoint = {
  id: string
  name: string
  region: string
  rate: number
  lat: number
  lon: number
  role: string
  seniority: string
  lowest: boolean
}

export type Board = {
  role: { id: string; label: string; family: string }
  top_locations: TopLocation[]
  map_points: MapPoint[]
  evidence: Evidence
}

export type Band = {
  level: string
  median: number
  low: number
  high: number
  supply: number
  demand: number
}

export type Rates = {
  role: { id: string; label: string; family: string }
  focus: Place & {
  hourly_rate: number | null
  pay_low: number | null
  pay_high: number | null
  supply: number
  demand: number
  seniority: string
    coverage: number | null
  }
  bands: Band[]
  talent: Band[]
  evidence: Evidence
}

export type CompareColumn = {
  id: string
  name: string
  subtitle: string
  level: string
  hourly_rate: number | null
  pay_low: number | null
  pay_high: number | null
  supply: number
  demand: number
}

export type CompareResult = {
  role: { id: string; label: string; family: string }
  seniority: string
  columns: CompareColumn[]
  evidence: Evidence
}

export type Screen = 'setup' | 'rates' | 'compare'
