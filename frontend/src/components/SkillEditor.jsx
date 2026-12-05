import { useState } from 'react'
import SkillBadge from './SkillBadge'

/** Add/remove skills. `inferred` names are shown in amber so users can review them. */
export default function SkillEditor({ skills, onChange, inferred = [] }) {
  const [value, setValue] = useState('')
  const add = () => {
    const name = value.trim().toLowerCase()
    if (name && !skills.includes(name)) onChange([...skills, name])
    setValue('')
  }
  return (
    <div>
      <div className="badges" style={{ marginBottom: '.75rem' }}>
        {skills.length === 0 && <span className="muted">No skills yet.</span>}
        {skills.map((s) => (
          <SkillBadge key={s} name={s} variant={inferred.includes(s) ? 'inferred' : ''} onRemove={() => onChange(skills.filter((x) => x !== s))} />
        ))}
      </div>
      <div className="row" style={{ gap: '.5rem' }}>
        <input
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              e.preventDefault()
              add()
            }
          }}
          placeholder="Add a skill, e.g. react"
          aria-label="New skill"
        />
        <button type="button" className="btn secondary" style={{ flex: '0 0 auto' }} onClick={add}>Add</button>
      </div>
    </div>
  )
}
