import { useEffect, useState } from 'react'
import { Check, X } from 'lucide-react'
import { matchRoles, searchSkills } from '../api'
import type { RoleHit } from '../types'

export function AddRolesDialog({
  initial,
  onClose,
  onSave,
}: {
  initial: RoleHit[]
  onClose: () => void
  onSave: (roles: RoleHit[]) => void
}) {
  const [skillQuery, setSkillQuery] = useState('')
  const [skillHits, setSkillHits] = useState<{ name: string }[]>([])
  const [skills, setSkills] = useState<string[]>(['Data Analysis', 'Project Management', 'Cybersecurity', 'SQL', 'Data Visualization'])
  const [expanded, setExpanded] = useState(false)
  const [roles, setRoles] = useState<RoleHit[]>([])
  const [picked, setPicked] = useState<Record<string, RoleHit>>(() => Object.fromEntries(initial.map((role) => [role.id, role])))

  useEffect(() => {
    const handle = window.setTimeout(() => {
      if (!skillQuery.trim()) {
        setSkillHits([])
        return
      }
      searchSkills(skillQuery).then((body) => setSkillHits(body.skills)).catch(() => setSkillHits([]))
    }, 180)
    return () => window.clearTimeout(handle)
  }, [skillQuery])

  useEffect(() => {
    matchRoles(skills).then((body) => setRoles(body.roles)).catch(() => setRoles([]))
  }, [skills])

  const visible = expanded ? skills : skills.slice(0, 3)
  const hidden = skills.length - visible.length

  function toggle(role: RoleHit) {
    setPicked((current) => {
      const next = { ...current }
      if (next[role.id]) delete next[role.id]
      else next[role.id] = role
      return next
    })
  }

  return (
    <div className="modal-back" onMouseDown={onClose}>
      <div className="modal" onMouseDown={(event) => event.stopPropagation()} role="dialog" aria-label="Add Roles">
        <h2>Add Roles</h2>
        <div className="block-label" style={{ marginTop: 18 }}>Skills</div>
        <p className="sub">You can add skills if required in order to find matching roles.</p>
        <input className="field" placeholder="Search & add skills..." value={skillQuery} onChange={(event) => setSkillQuery(event.target.value)} />
        {skillHits.length > 0 && (
          <div className="results">
            {skillHits.map((hit) => (
              <button key={hit.name} type="button" onClick={() => {
                setSkills((current) => current.includes(hit.name) ? current : [...current, hit.name])
                setSkillQuery('')
                setSkillHits([])
              }}>{hit.name}</button>
            ))}
          </div>
        )}
        <div className="skill-row">
          {visible.map((skill) => (
            <span className="chip" key={skill}>
              {skill}
              <button className="icon-btn" type="button" aria-label={`Remove ${skill}`} onClick={() => setSkills((current) => current.filter((item) => item !== skill))}>
                <X size={14} />
              </button>
            </span>
          ))}
          {hidden > 0 && <button className="chip" type="button" onClick={() => setExpanded(true)}>+{hidden}</button>}
        </div>
        <button className="btn black" type="button" onClick={() => matchRoles(skills).then((body) => setRoles(body.roles))}>Find Matching Roles</button>

        <div className="block-label" style={{ marginTop: 22 }}>Roles</div>
        <p className="sub">We have matched few roles based on your skills selection, you can add more roles if required.</p>
        <div className="role-list">
          {roles.map((role) => {
            const on = Boolean(picked[role.id])
            return (
              <button key={role.id} type="button" className={on ? 'role-option on' : 'role-option'} onClick={() => toggle(role)}>
                <span className="box">{on && <Check size={12} />}</span>
                <span>
                  <strong>{role.label}</strong>
                  <small>
                    {(role.skills ?? []).map((skill) => `${skill.name} [${skill.percent}%]`).join(' · ')}
                  </small>
                </span>
              </button>
            )
          })}
        </div>
        <div className="modal-foot">
          <span>{Object.keys(picked).length} roles selected</span>
          <button className="btn" type="button" onClick={onClose}>Cancel</button>
          <button className="btn black" type="button" onClick={() => onSave(Object.values(picked))}>Save</button>
        </div>
      </div>
    </div>
  )
}
