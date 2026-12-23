import { useState } from 'react'
import { ComposableMap, Geographies, Geography, Marker } from 'react-simple-maps'
import { Bookmark, Plus, Search } from 'lucide-react'
import type { MapPoint } from '../types'

const GEO = '/countries-110m.json'

export function MapExplore({
  points,
  onAdd,
}: {
  points: MapPoint[]
  onAdd: (id: string) => void
}) {
  const [hover, setHover] = useState<MapPoint | null>(null)
  const [query, setQuery] = useState('')
  const shown = points.filter((point) => point.name.toLowerCase().includes(query.trim().toLowerCase()))

  return (
    <div className="map-wrap">
      <label className="search map-search">
        <Search size={16} color="#8d8d92" />
        <input placeholder="Search by country, state, or city" value={query} onChange={(event) => setQuery(event.target.value)} />
      </label>
      <ComposableMap projectionConfig={{ scale: 145, center: [10, 15] }} width={860} height={460}>
        <Geographies geography={GEO}>
          {({ geographies }) => geographies.map((geo) => (
            <Geography key={geo.rsmKey} geography={geo} fill="#ececef" stroke="#ffffff" strokeWidth={0.6} style={{ default: { outline: 'none' }, hover: { outline: 'none' }, pressed: { outline: 'none' } }} />
          ))}
        </Geographies>
        {shown.map((point) => (
          <Marker key={point.id} coordinates={[point.lon, point.lat]}>
            <g
              onMouseEnter={() => setHover(point)}
              onMouseLeave={() => setHover((current) => current?.id === point.id ? null : current)}
              onClick={() => onAdd(point.id)}
              style={{ cursor: 'pointer' }}
            >
              <rect x={-28} y={-14} width={56} height={26} rx={6} fill={point.lowest ? '#1a1a1a' : '#ffffff'} stroke="#d8d8dc" />
              <text textAnchor="middle" y={3} fontSize={12} fontWeight={700} fill={point.lowest ? '#ffffff' : '#1c1c1e'}>
                ${point.rate}
              </text>
            </g>
          </Marker>
        ))}
      </ComposableMap>
      {hover && (
        <div className="map-tooltip" style={{ left: 24, bottom: 18 }}>
          <strong>{hover.name}{hover.lowest ? ' · Lowest rate' : ''}</strong>
          <small>{hover.role}</small>
          <small style={{ display: 'block', color: '#8d8d92' }}>{hover.seniority}</small>
          <div className="rate">${hover.rate} / hr</div>
          <div style={{ display: 'flex', gap: 8, marginTop: 8 }}>
            <Bookmark size={16} />
            <button className="icon-btn" type="button" onClick={() => onAdd(hover.id)} aria-label="Add location"><Plus size={16} /></button>
          </div>
        </div>
      )}
    </div>
  )
}
