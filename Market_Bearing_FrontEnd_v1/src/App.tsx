import { useEffect, useMemo, useState, type ReactNode } from 'react'
import { ArrowLeft, ArrowRight, Bookmark, ChevronDown, Download, Globe, MapPin, Plus, Search, X } from 'lucide-react'
import { loadBoard, loadCompare, loadRates, searchLocations } from './api'
import { AddRolesDialog } from './components/AddRolesDialog'
import { MapExplore } from './components/MapExplore'
import { QueryDetails } from './components/QueryDetails'
import { count, money, range } from './format'
import type { Board, CompareResult, Evidence, Place, Rates, RoleHit, Screen } from './types'

const MENUS = ['Menu Item 1', 'Menu Item 2', 'Menu Item 3']
const SENIORITY = ['All', 'Entry', 'Junior', 'Associate', 'Senior', 'Director']
const RANKS = [
  { id: 'all', label: 'All' },
  { id: 'lowest_rate', label: 'Lowest Rate' },
  { id: 'greatest_supply', label: 'Greatest Supply' },
]

type Draft = { roles: RoleHit[]; places: Place[]; focusRole: string | null }

function loadDraft(): Draft {
  try {
    const raw = localStorage.getItem('market-bearings-draft')
    if (!raw) return { roles: [], places: [], focusRole: null }
    return JSON.parse(raw) as Draft
  } catch {
    return { roles: [], places: [], focusRole: null }
  }
}

export default function App() {
  const stored = useMemo(loadDraft, [])
  const [menu, setMenu] = useState(1)
  const [screen, setScreen] = useState<Screen>('setup')
  const [roles, setRoles] = useState<RoleHit[]>(stored.roles)
  const [focusRole, setFocusRole] = useState<string | null>(stored.focusRole)
  const [places, setPlaces] = useState<Place[]>(stored.places)
  const [saved, setSaved] = useState<Draft>(stored)
  const [dialog, setDialog] = useState(false)
  const [view, setView] = useState<'list' | 'explore'>('list')
  const [rank, setRank] = useState('lowest_rate')
  const [rankOpen, setRankOpen] = useState(false)
  const [board, setBoard] = useState<Board | null>(null)
  const [query, setQuery] = useState('')
  const [hits, setHits] = useState<Place[]>([])
  const [recent, setRecent] = useState<Place[]>([])
  const [favourites, setFavourites] = useState<string[]>([])
  const [showFav, setShowFav] = useState(false)
  const [seniority, setSeniority] = useState('All')
  const [focusPlace, setFocusPlace] = useState<string | null>(places[0]?.id ?? null)
  const [openFilter, setOpenFilter] = useState<string | null>(null)
  const [rates, setRates] = useState<Rates | null>(null)
  const [compare, setCompare] = useState<CompareResult | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState<string | null>(null)
  const [navOpen, setNavOpen] = useState(false)

  const role = roles.find((item) => item.id === focusRole) ?? roles[0] ?? null
  const ready = Boolean(role && places.length)
  const dirty = JSON.stringify({ roles, places, focusRole }) !== JSON.stringify(saved)

  useEffect(() => {
    Promise.all([searchLocations('New York'), searchLocations('Los Angeles')]).then(([ny, la]) => {
      const seeds = ['new-york', 'los-angeles']
        .map((id) => [...ny.locations, ...la.locations].find((place) => place.id === id))
        .filter((place): place is Place => Boolean(place))
      setRecent(seeds)
    }).catch(() => undefined)
  }, [])

  useEffect(() => {
    if (!role) {
      setBoard(null)
      return
    }
    let cancel = false
    setBusy('Loading location rates from Snowflake…')
    setError(null)
    loadBoard(role.id, rank)
      .then((body) => { if (!cancel) setBoard(body) })
      .catch((reason: Error) => { if (!cancel) setError(reason.message) })
      .finally(() => { if (!cancel) setBusy(null) })
    return () => { cancel = true }
  }, [role, rank])

  useEffect(() => {
    if (!query.trim()) {
      setHits([])
      return
    }
    const handle = window.setTimeout(() => {
      searchLocations(query).then((body) => setHits(body.locations)).catch(() => setHits([]))
    }, 160)
    return () => window.clearTimeout(handle)
  }, [query])

  useEffect(() => {
    if (screen !== 'rates' || !role || !focusPlace) return
    let cancel = false
    setBusy('Loading rates from Snowflake…')
    setError(null)
    loadRates(role.id, places, focusPlace, seniority === 'All' ? 'all' : seniority)
      .then((body) => { if (!cancel) setRates(body) })
      .catch((reason: Error) => { if (!cancel) setError(reason.message) })
      .finally(() => { if (!cancel) setBusy(null) })
    return () => { cancel = true }
  }, [screen, role, places, focusPlace, seniority])

  useEffect(() => {
    if (screen !== 'compare' || !role || places.length === 0) return
    let cancel = false
    setBusy('Loading the comparison from Snowflake…')
    setError(null)
    loadCompare(role.id, places, seniority === 'All' ? 'all' : seniority)
      .then((body) => { if (!cancel) setCompare(body) })
      .catch((reason: Error) => { if (!cancel) setError(reason.message) })
      .finally(() => { if (!cancel) setBusy(null) })
    return () => { cancel = true }
  }, [screen, role, places, seniority])

  function addPlace(place: Place) {
    if (!role) return
    setPlaces((current) => current.some((item) => item.id === place.id) ? current : [...current, place])
    setFocusPlace(place.id)
    setRecent((current) => [place, ...current.filter((item) => item.id !== place.id)].slice(0, 5))
    setQuery('')
    setHits([])
  }

  function addById(id: string) {
    const fromBoard = board?.top_locations.find((item) => item.id === id)
    searchLocations(fromBoard?.name ?? id).then((body) => {
      const place = body.locations.find((item) => item.id === id) ?? body.locations[0]
      if (place) addPlace(place)
    }).catch(() => undefined)
  }

  function save() {
    const next = { roles, places, focusRole }
    setSaved(next)
    localStorage.setItem('market-bearings-draft', JSON.stringify(next))
  }

  function cancel() {
    setRoles(saved.roles)
    setPlaces(saved.places)
    setFocusRole(saved.focusRole)
  }

  function exportCsv() {
    if (!compare) return
    const header = ['Metric', ...compare.columns.map((column) => column.name)]
    const lines = [
      header,
      ['Hourly rate', ...compare.columns.map((column) => money(column.hourly_rate))],
      ['Pay Rate range', ...compare.columns.map((column) => range(column.pay_low, column.pay_high))],
      ['Talent Supply', ...compare.columns.map((column) => String(column.supply))],
      ['Market Demand', ...compare.columns.map((column) => String(column.demand))],
      [],
      ['SQL'],
      ...compare.evidence.sql.map((statement) => [statement]),
    ]
    const csv = lines.map((line) => line.map((cell) => `"${String(cell).replaceAll('"', '""')}"`).join(',')).join('\n')
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'market-bearings-comparison.csv'
    link.click()
    URL.revokeObjectURL(url)
  }

  const basket = showFav ? places.filter((place) => favourites.includes(place.id)) : places
  const evidence: Evidence | null = screen === 'compare'
    ? compare?.evidence ?? null
    : screen === 'rates'
      ? rates?.evidence ?? null
      : board?.evidence ?? null

  return (
    <div className="app">
      <aside className={navOpen ? 'sidebar open' : 'sidebar'}>
        <div className="brand">Main Menu</div>
        <div className="brand-sub">Placeholder</div>
        <nav className="nav">
          {MENUS.map((label, index) => (
            <button key={label} className={menu === index ? 'active' : ''} type="button" onClick={() => { setMenu(index); setNavOpen(false) }}>
              {label}
            </button>
          ))}
        </nav>
      </aside>
      <main className="main">
        {menu !== 1 ? <Placeholder /> : screen === 'compare' ? (
          <>
          <p className="sub">Salary and openings cover 1 Jan 2025 through the latest snapshot.</p>
          {busy && <p className="status">{busy}</p>}
          {error && <p className="status error">{error}</p>}
          <CompareView
            compare={compare}
            role={role}
            places={places}
            seniority={seniority}
            focusPlace={focusPlace}
            openFilter={openFilter}
            setOpenFilter={setOpenFilter}
            setSeniority={setSeniority}
            setFocusRole={setFocusRole}
            roles={roles}
            setFocusPlace={setFocusPlace}
            onBack={() => setScreen('rates')}
            onExport={exportCsv}
            onDetails={() => setScreen('rates')}
          />
          <QueryDetails evidence={evidence} />
          </>
        ) : (
          <>
            <div className="topbar">
              <button className="btn nav-toggle" type="button" onClick={() => setNavOpen((open) => !open)}>Menu</button>
              <div className="crumbs">Breadcrumb 1 / <strong>Breadcrumb 2</strong></div>
              <div className="actions">
                <button className="btn" type="button" onClick={cancel}>Cancel</button>
                <button className={dirty ? 'btn black' : 'btn ghost'} type="button" onClick={save} disabled={!dirty}>Save</button>
              </div>
            </div>
            <h1>Market Bearings</h1>
            <div className="stepper">
              <button className={screen === 'setup' ? 'step on' : 'step'} type="button" onClick={() => setScreen('setup')}>
                <span className="num">1</span> Roles & Location
              </button>
              <button className={screen === 'rates' ? 'step on' : 'step'} type="button" onClick={() => ready && setScreen('rates')}>
                <span className="num">2</span> View Rates
              </button>
            </div>
            <p className="sub">Salary and openings cover 1 Jan 2025 through the latest snapshot.</p>
            {busy && <p className="status">{busy}</p>}
            {error && <p className="status error">{error}</p>}
            {screen === 'setup' ? (
              <Setup
                roles={roles}
                role={role}
                setFocusRole={setFocusRole}
                removeRole={(id) => {
                  const next = roles.filter((item) => item.id !== id)
                  setRoles(next)
                  setFocusRole((current) => current === id ? next[0]?.id ?? null : current)
                }}
                openDialog={() => setDialog(true)}
                view={view}
                setView={setView}
                rank={rank}
                setRank={setRank}
                rankOpen={rankOpen}
                setRankOpen={setRankOpen}
                board={board}
                query={query}
                setQuery={setQuery}
                hits={hits}
                recent={recent}
                addPlace={addPlace}
                addById={addById}
                places={basket}
                allCount={places.length}
                showFav={showFav}
                setShowFav={setShowFav}
                favourites={favourites}
                toggleFav={(id) => setFavourites((current) => current.includes(id) ? current.filter((item) => item !== id) : [...current, id])}
                removePlace={(id) => setPlaces((current) => current.filter((place) => place.id !== id))}
                clear={() => setPlaces([])}
                ready={ready}
                onRates={() => {
                  setFocusPlace((current) => current ?? places[0]?.id ?? null)
                  setScreen('rates')
                }}
              />
            ) : (
              <RatesView
                rates={rates}
                roles={roles}
                places={places}
                seniority={seniority}
                focusPlace={focusPlace}
                openFilter={openFilter}
                setOpenFilter={setOpenFilter}
                setFocusRole={setFocusRole}
                setFocusPlace={setFocusPlace}
                setSeniority={setSeniority}
                onCompare={() => setScreen('compare')}
              />
            )}
            <QueryDetails evidence={evidence} />
          </>
        )}
      </main>
      {dialog && (
        <AddRolesDialog
          initial={roles}
          onClose={() => setDialog(false)}
          onSave={(next) => {
            setRoles(next)
            setFocusRole((current) => next.some((role) => role.id === current) ? current : next[0]?.id ?? null)
            setDialog(false)
          }}
        />
      )}
    </div>
  )
}

function Placeholder() {
  return (
    <div className="placeholder-page">
      <h1>Placeholder</h1>
      <p>This menu item is a placeholder in the product shell.</p>
    </div>
  )
}

function Setup(props: {
  roles: RoleHit[]
  role: RoleHit | null
  setFocusRole: (id: string) => void
  removeRole: (id: string) => void
  openDialog: () => void
  view: 'list' | 'explore'
  setView: (view: 'list' | 'explore') => void
  rank: string
  setRank: (rank: string) => void
  rankOpen: boolean
  setRankOpen: (open: boolean) => void
  board: Board | null
  query: string
  setQuery: (value: string) => void
  hits: Place[]
  recent: Place[]
  addPlace: (place: Place) => void
  addById: (id: string) => void
  places: Place[]
  allCount: number
  showFav: boolean
  setShowFav: (value: boolean) => void
  favourites: string[]
  toggleFav: (id: string) => void
  removePlace: (id: string) => void
  clear: () => void
  ready: boolean
  onRates: () => void
}) {
  const rankLabel = RANKS.find((item) => item.id === props.rank)?.label ?? 'All'
  return (
    <>
      <section className="card roles-card">
        <div>
          <h2>Roles</h2>
          {props.roles.length === 0 ? (
            <p className="sub">Add at least one role to start selecting location(s).</p>
          ) : (
            <>
              <p className="sub">{props.roles.length} Roles · Click to focus</p>
              <div className="role-chips">
                {props.roles.map((role) => (
                  <button key={role.id} className={props.role?.id === role.id ? 'chip focus' : 'chip'} type="button" onClick={() => props.setFocusRole(role.id)}>
                    {role.label}
                    <X size={14} onClick={(event) => { event.stopPropagation(); props.removeRole(role.id) }} />
                  </button>
                ))}
                <button className="btn" type="button" onClick={props.openDialog}><Plus size={14} /> Add Role(s)</button>
              </div>
            </>
          )}
        </div>
        {props.roles.length === 0 && <button className="btn black" type="button" onClick={props.openDialog}><Plus size={14} /> Add Role(s)</button>}
      </section>

      <div className="section-title">Locations</div>
      <div className="loc-grid">
        <section className="card loc-main">
          <div className="loc-tools">
            <div className="seg">
              <button className={props.view === 'list' ? 'on' : ''} type="button" onClick={() => props.setView('list')}>List View</button>
              <button className={props.view === 'explore' ? 'on' : ''} type="button" onClick={() => props.setView('explore')}>Explore</button>
            </div>
            <div className="select-type">
              Select Type
              <button className="filter-chip" type="button" onClick={() => props.setRankOpen(!props.rankOpen)}>
                {rankLabel} <ChevronDown size={14} />
              </button>
              {props.rankOpen && (
                <div className="menu">
                  {RANKS.map((item) => (
                    <button key={item.id} className={item.id === props.rank ? 'on' : ''} type="button" onClick={() => { props.setRank(item.id); props.setRankOpen(false) }}>
                      {item.label}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>

          {props.view === 'explore' && props.board ? (
            <MapExplore points={props.board.map_points} onAdd={props.addById} />
          ) : (
            <>
              {props.role && props.board && (
                <>
                  <div className="block-label">Top 5 Locations</div>
                  <div className="top-row">
                    {props.board.top_locations.map((place, index) => (
                      <article className="place-card" key={place.id}>
                        <div className="place-top">
                          <span>{String(index + 1).padStart(2, '0')}</span>
                          <span style={{ display: 'flex', gap: 8 }}>
                            <Bookmark size={15} />
                            <button className="icon-btn" type="button" aria-label={`Add ${place.name}`} onClick={() => props.addById(place.id)}><Plus size={15} /></button>
                          </span>
                        </div>
                        <h3>{place.name} <span className="price">{money(place.rate)}</span></h3>
                        <div className="region">{place.region}</div>
                        <div className="ratio">{place.ratio} Supply vs Demand</div>
                      </article>
                    ))}
                  </div>
                </>
              )}
              <div className="find">
                <div className="block-label">Find a specific location</div>
                <p>Search countries, states/provinces, and metro cities for your selection.</p>
                <div className="search-row">
                  <label className="search">
                    <Search size={16} color="#8d8d92" />
                    <input placeholder="Search by country, state, or city" value={props.query} onChange={(event) => props.setQuery(event.target.value)} />
                  </label>
                  <button className="btn" type="button" disabled={!props.role}>Search</button>
                </div>
                {props.hits.length > 0 && (
                  <div className="results">
                    {props.hits.map((place) => (
                      <button key={place.id} type="button" onClick={() => props.addPlace(place)}>
                        <span className="pin">{place.level === 'country' ? <Globe size={14} /> : <MapPin size={14} />}</span>
                        <span className="grow"><strong>{place.name}</strong><small>{place.subtitle}</small></span>
                        <Plus size={14} /> Add
                      </button>
                    ))}
                  </div>
                )}
                {props.role && props.recent.length > 0 && (
                  <div className="recent">
                    <div className="kicker">RECENT SEARCHES</div>
                    {props.recent.map((place) => (
                      <div className="recent-row" key={place.id}>
                        <span className="pin"><MapPin size={14} /></span>
                        <span className="grow"><strong>{place.name}</strong><small>{place.subtitle}</small></span>
                        <Bookmark size={15} />
                        <button className="icon-btn" type="button" onClick={() => props.addPlace(place)}><Plus size={14} /> Add</button>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </>
          )}
        </section>
        <aside className="card selected">
          <div className="selected-head">
            <strong>Selected Locations</strong>
            <button className="linkish" type="button" onClick={() => props.setShowFav(!props.showFav)}>My Favourites</button>
          </div>
          {props.places.length === 0 ? <div className="empty-copy">No locations selected yet.</div> : (
            <>
              <div className="basket">
                {props.places.map((place) => (
                  <div className="basket-card" key={place.id}>
                    <span className="pin">{place.level === 'country' ? <Globe size={14} /> : <MapPin size={14} />}</span>
                    <span className="grow"><strong>{place.name}</strong><small>{place.subtitle}</small></span>
                    <button className="icon-btn" type="button" aria-label="Favourite" onClick={() => props.toggleFav(place.id)}>
                      <Bookmark size={15} fill={props.favourites.includes(place.id) ? '#1a1a1a' : 'none'} />
                    </button>
                    <button className="icon-btn" type="button" aria-label="Remove" onClick={() => props.removePlace(place.id)}><X size={15} /></button>
                  </div>
                ))}
              </div>
              <div className="basket-foot">
                <span>{props.allCount} locations selected</span>
                <button type="button" onClick={props.clear}>Clear all</button>
              </div>
            </>
          )}
        </aside>
      </div>
      <div className="page-foot">
        <span>{props.ready ? 'Review rates for the focused role and selected locations.' : 'Add at least one role and one location to view rates.'}</span>
        <button className={props.ready ? 'btn black wide' : 'btn ghost wide'} type="button" disabled={!props.ready} onClick={props.onRates}>
          View Rates <ArrowRight size={16} />
        </button>
      </div>
    </>
  )
}

function RatesView(props: {
  rates: Rates | null
  roles: RoleHit[]
  places: Place[]
  seniority: string
  focusPlace: string | null
  openFilter: string | null
  setOpenFilter: (id: string | null) => void
  setFocusRole: (id: string) => void
  setFocusPlace: (id: string) => void
  setSeniority: (value: string) => void
  onCompare: () => void
}) {
  const focus = props.rates?.focus
  const place = props.places.find((item) => item.id === props.focusPlace)
  const role = props.roles.find((item) => item.id === props.rates?.role.id) ?? props.roles[0]
  const supplies = props.rates?.talent.map((band) => band.supply) ?? []
  const lows = props.rates?.bands.map((band) => band.low) ?? []
  const highs = props.rates?.bands.map((band) => band.high) ?? []
  const max = supplies.length ? Math.max(...supplies) : 1
  const scaleMin = lows.length ? Math.min(...lows) : 30
  const scaleMax = highs.length ? Math.max(...highs) : 60
  const span = Math.max(scaleMax - scaleMin, 1)
  return (
    <>
      <div className="block-label">View Rates</div>
      <div className="filters-label">Filters</div>
      <div className="filters">
        <Filter label={`Role: ${role?.label ?? 'Role'}`} open={props.openFilter === 'role'} onToggle={() => props.setOpenFilter(props.openFilter === 'role' ? null : 'role')}>
          {props.roles.map((item) => <button key={item.id} type="button" onClick={() => { props.setFocusRole(item.id); props.setOpenFilter(null) }}>{item.label}</button>)}
        </Filter>
        <Filter label={`Location: ${place?.name ?? 'Location'}`} open={props.openFilter === 'location'} onToggle={() => props.setOpenFilter(props.openFilter === 'location' ? null : 'location')}>
          {props.places.map((item) => <button key={item.id} type="button" onClick={() => { props.setFocusPlace(item.id); props.setOpenFilter(null) }}>{item.name}</button>)}
        </Filter>
        <Filter label={`Seniority: ${props.seniority}`} open={props.openFilter === 'seniority'} onToggle={() => props.setOpenFilter(props.openFilter === 'seniority' ? null : 'seniority')}>
          {SENIORITY.map((item) => <button key={item} type="button" onClick={() => { props.setSeniority(item); props.setOpenFilter(null) }}>{item}</button>)}
        </Filter>
        <span className="filter-chip">Currency: USD <ChevronDown size={14} /></span>
      </div>
      {focus && focus.hourly_rate == null && (
        <p className="status">No pay or supply rows matched {place?.name ?? 'this location'} for this role since 1 Jan 2025.</p>
      )}
      <div className="kpi-row">
        <article className="card kpi"><span>Hourly rate</span><strong>{focus ? money(focus.hourly_rate) : '—'}</strong><small>{props.seniority}</small></article>
        <article className="card kpi"><span>Talent supply</span><strong>{focus ? count(focus.supply) : '—'}</strong><small>Professionals</small></article>
        <article className="card kpi"><span>Market demand</span><strong>{focus ? count(focus.demand) : '—'}</strong><small>Open roles across all levels</small></article>
        <article className="card kpi"><span>Placeholder</span><strong>Placeholder</strong><small>Placeholder</small></article>
      </div>
      <div className="split">
        <section className="card panel">
          <div className="panel-head"><strong>Hourly rates by seniority</strong><span>USD / hr</span></div>
          <div className="hint">{place?.name ?? 'Location'} · {role?.label}</div>
          {(props.rates?.bands ?? []).map((band) => {
            const left = ((band.low - scaleMin) / span) * 100
            const width = Math.max(((band.high - band.low) / span) * 100, 18)
            return (
              <div className="band" key={band.level}>
                <b>{band.level}</b>
                <div className="track">
                  <div className="pill" style={{ left: `${Math.min(left, 70)}%`, width: `${Math.min(width, 42)}%` }}>{money(band.median)}</div>
                </div>
                <span>{money(band.high)}</span>
              </div>
            )
          })}
          <div className="axis"><span>Lower Rate</span><span>Medium Rate</span><span>Higher Rate</span></div>
        </section>
        <section className="card panel">
          <div className="panel-head"><strong>Talent availability</strong></div>
          <div className="hint">Supply and demand by seniority</div>
          <div className="bars">
            {(props.rates?.talent ?? []).map((band) => (
              <div className="bar-col" key={band.level}>
                <div className="bar-pair">
                  <div className="bar" style={{ height: `${Math.max(8, (band.supply / max) * 140)}px` }} />
                  <div className="bar demand" style={{ height: `${Math.max(6, (band.demand / max) * 140)}px` }} />
                </div>
                <span>{band.level}</span>
              </div>
            ))}
          </div>
          <div className="legend"><span><i className="dot" /> Supply</span><span><i className="dot light" /> Demand</span></div>
        </section>
      </div>
      <div className="page-foot">
        <span />
        <button className="btn black wide" type="button" onClick={props.onCompare}>Compare by selected locations <ArrowRight size={16} /></button>
      </div>
    </>
  )
}

function CompareView(props: {
  compare: CompareResult | null
  role: RoleHit | null
  places: Place[]
  seniority: string
  focusPlace: string | null
  openFilter: string | null
  setOpenFilter: (id: string | null) => void
  setSeniority: (value: string) => void
  setFocusRole: (id: string) => void
  roles: RoleHit[]
  setFocusPlace: (id: string) => void
  onBack: () => void
  onExport: () => void
  onDetails: () => void
}) {
  const place = props.places.find((item) => item.id === props.focusPlace) ?? props.places[0]
  const extra = Math.max(props.places.length - 1, 0)
  const columns = props.compare?.columns ?? []
  return (
    <>
      <div className="topbar">
        <div className="crumbs">Breadcrumb 1 / <strong>Breadcrumb 2</strong></div>
        <button className="btn" type="button" onClick={props.onExport}><Download size={15} /> Export comparison</button>
      </div>
      <button className="back" type="button" onClick={props.onBack}><ArrowLeft size={16} /> Back to view rates</button>
      <h1>Compare by Location</h1>
      <div className="filters-label">Filters</div>
      <div className="filters">
        <Filter label={`Role: ${props.role?.label ?? 'Role'}`} open={props.openFilter === 'role'} onToggle={() => props.setOpenFilter(props.openFilter === 'role' ? null : 'role')}>
          {props.roles.map((item) => <button key={item.id} type="button" onClick={() => { props.setFocusRole(item.id); props.setOpenFilter(null) }}>{item.label}</button>)}
        </Filter>
        <Filter label={`Location: ${place?.name ?? 'Location'}${extra ? `, +${extra}` : ''}`} open={props.openFilter === 'location'} onToggle={() => props.setOpenFilter(props.openFilter === 'location' ? null : 'location')}>
          {props.places.map((item) => <button key={item.id} type="button" onClick={() => { props.setFocusPlace(item.id); props.setOpenFilter(null) }}>{item.name}</button>)}
        </Filter>
        <Filter label={`Seniority: ${props.seniority}`} open={props.openFilter === 'seniority'} onToggle={() => props.setOpenFilter(props.openFilter === 'seniority' ? null : 'seniority')}>
          {SENIORITY.map((item) => <button key={item} type="button" onClick={() => { props.setSeniority(item); props.setOpenFilter(null) }}>{item}</button>)}
        </Filter>
        <span className="filter-chip">Currency: USD <ChevronDown size={14} /></span>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Location<small>{props.role?.label}</small></th>
              {columns.map((column) => <th key={column.id}>{column.name}<small>{column.subtitle}</small></th>)}
            </tr>
          </thead>
          <tbody>
            <tr><td className="metric">Hourly rate</td>{columns.map((column) => <td key={column.id}>{money(column.hourly_rate)}</td>)}</tr>
            <tr><td className="metric">Pay Rate range</td>{columns.map((column) => <td key={column.id}>{range(column.pay_low, column.pay_high)}</td>)}</tr>
            <tr><td className="metric">Talent Supply</td>{columns.map((column) => <td key={column.id}>{count(column.supply)}</td>)}</tr>
            <tr><td className="metric">Market Demand</td>{columns.map((column) => <td key={column.id}>{count(column.demand)}</td>)}</tr>
          </tbody>
        </table>
      </div>
      <div className="page-foot">
        <span />
        <button className="btn black wide" type="button" onClick={props.onDetails}>View Role Details <ArrowRight size={16} /></button>
      </div>
    </>
  )
}

function Filter({ label, open, onToggle, children }: { label: string; open: boolean; onToggle: () => void; children: ReactNode }) {
  return (
    <div className="filter-pop">
      <button className="filter-chip" type="button" onClick={onToggle}>{label} <ChevronDown size={14} /></button>
      {open && <div className="menu">{children}</div>}
    </div>
  )
}
