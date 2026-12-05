import { useEffect, useState } from 'react'
import { profileService } from '../services'
import { errorMessage } from '../services/api'
import { JOB_TYPES } from '../utils/format'
import ErrorMessage from '../components/ErrorMessage'
import LoadingSpinner from '../components/LoadingSpinner'
import SkillEditor from '../components/SkillEditor'

const EMPTY_EDU = { institution: '', degree: '', field_of_study: '', end_year: '' }
const EMPTY_EXP = { company: '', title: '', description: '', start_date: '', end_date: '' }
const clean = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, v === '' ? null : v]))

export default function Profile() {
  const [form, setForm] = useState(null)
  const [skills, setSkills] = useState([])
  const [education, setEducation] = useState([])
  const [experience, setExperience] = useState([])
  const [edu, setEdu] = useState(EMPTY_EDU)
  const [exp, setExp] = useState(EMPTY_EXP)
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)
  const [saving, setSaving] = useState(false)

  const hydrate = (p) => {
    setForm({
      full_name: p.full_name, headline: p.headline || '', summary: p.summary || '', location: p.location || '',
      desired_role: p.desired_role || '', preferred_job_type: p.preferred_job_type || '', preferred_location: p.preferred_location || '',
    })
    setSkills(p.skills.map((s) => s.name))
    setEducation(p.education.map(({ id, ...rest }) => rest))
    setExperience(p.experience.map(({ id, ...rest }) => rest))
  }

  const load = () => profileService.get().then(hydrate).catch((err) => setError(errorMessage(err)))
  useEffect(() => { load() }, [])

  const save = async (e) => {
    e.preventDefault(); setSaving(true); setError(''); setSaved(false)
    try {
      hydrate(await profileService.update({ ...clean(form), full_name: form.full_name, skills, education, experience }))
      setSaved(true)
    } catch (err) { setError(errorMessage(err)) }
    finally { setSaving(false) }
  }

  if (!form) return error ? <ErrorMessage message={error} onRetry={load} /> : <LoadingSpinner />
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  const addEdu = () => {
    if (!edu.institution.trim()) return
    setEducation([...education, { ...clean(edu), end_year: edu.end_year ? Number(edu.end_year) : null, start_year: null }])
    setEdu(EMPTY_EDU)
  }
  const addExp = () => {
    if (!exp.company.trim() || !exp.title.trim()) return
    setExperience([...experience, clean(exp)])
    setExp(EMPTY_EXP)
  }

  return (
    <form onSubmit={save}>
      <div className="page-head">
        <h1 style={{ fontSize: '2rem' }}>Profile</h1>
        <p>Keep this up to date. Recommendations are based on it.</p>
      </div>
      <ErrorMessage message={error} />
      {saved && <div className="notice" role="status">Profile saved.</div>}

      <div className="card">
        <h2>About you</h2>
        <div className="row">
          <div className="field"><label htmlFor="fn">Full name</label><input id="fn" value={form.full_name} onChange={set('full_name')} required minLength={2} /></div>
          <div className="field"><label htmlFor="hl">Headline</label><input id="hl" value={form.headline} onChange={set('headline')} placeholder="e.g. Final-year CSE student" /></div>
          <div className="field"><label htmlFor="lc">Location</label><input id="lc" value={form.location} onChange={set('location')} /></div>
        </div>
        <div className="field"><label htmlFor="sm">Summary</label><textarea id="sm" value={form.summary} onChange={set('summary')} /></div>
      </div>

      <div className="card">
        <h2>Career preferences</h2>
        <div className="row">
          <div className="field"><label htmlFor="dr">Target role</label><input id="dr" value={form.desired_role} onChange={set('desired_role')} /></div>
          <div className="field"><label htmlFor="pt">Job type</label>
            <select id="pt" value={form.preferred_job_type} onChange={set('preferred_job_type')}><option value="">No preference</option>{JOB_TYPES.map((t) => <option key={t}>{t}</option>)}</select>
          </div>
          <div className="field"><label htmlFor="pl">Preferred location</label><input id="pl" value={form.preferred_location} onChange={set('preferred_location')} /></div>
        </div>
      </div>

      <div className="card"><h2>Skills</h2><SkillEditor skills={skills} onChange={setSkills} /></div>

      <div className="card">
        <h2>Education</h2>
        {education.length === 0 && <p className="muted">No education added.</p>}
        {education.map((e, i) => (
          <p key={i}><strong>{e.institution}</strong>{e.degree ? `, ${e.degree}` : ''}{e.field_of_study ? ` in ${e.field_of_study}` : ''}{e.end_year ? ` (${e.end_year})` : ''}{' '}
            <button type="button" className="btn small danger" onClick={() => setEducation(education.filter((_, x) => x !== i))}>Remove</button></p>
        ))}
        <div className="row">
          <input aria-label="Institution" placeholder="Institution" value={edu.institution} onChange={(e) => setEdu({ ...edu, institution: e.target.value })} />
          <input aria-label="Degree" placeholder="Degree" value={edu.degree} onChange={(e) => setEdu({ ...edu, degree: e.target.value })} />
          <input aria-label="Field of study" placeholder="Field of study" value={edu.field_of_study} onChange={(e) => setEdu({ ...edu, field_of_study: e.target.value })} />
          <input aria-label="Graduation year" type="number" placeholder="Year" value={edu.end_year} onChange={(e) => setEdu({ ...edu, end_year: e.target.value })} />
        </div>
        <button type="button" className="btn small secondary" style={{ marginTop: '.75rem' }} onClick={addEdu}>Add education</button>
      </div>

      <div className="card">
        <h2>Experience</h2>
        {experience.length === 0 && <p className="muted">No experience added.</p>}
        {experience.map((e, i) => (
          <p key={i}><strong>{e.title}</strong> at {e.company}{e.start_date ? ` (${e.start_date} – ${e.end_date || 'present'})` : ''}{' '}
            <button type="button" className="btn small danger" onClick={() => setExperience(experience.filter((_, x) => x !== i))}>Remove</button></p>
        ))}
        <div className="row">
          <input aria-label="Job title" placeholder="Title" value={exp.title} onChange={(e) => setExp({ ...exp, title: e.target.value })} />
          <input aria-label="Company" placeholder="Company" value={exp.company} onChange={(e) => setExp({ ...exp, company: e.target.value })} />
          <input aria-label="Start date" placeholder="Start (e.g. 2024-06)" value={exp.start_date} onChange={(e) => setExp({ ...exp, start_date: e.target.value })} />
          <input aria-label="End date" placeholder="End (blank = present)" value={exp.end_date} onChange={(e) => setExp({ ...exp, end_date: e.target.value })} />
        </div>
        <textarea aria-label="Description" placeholder="What did you do?" style={{ marginTop: '.5rem' }} value={exp.description} onChange={(e) => setExp({ ...exp, description: e.target.value })} />
        <button type="button" className="btn small secondary" style={{ marginTop: '.75rem' }} onClick={addExp}>Add experience</button>
      </div>

      <button className="btn" style={{ marginTop: '1rem' }} disabled={saving}>{saving ? 'Saving…' : 'Save profile'}</button>
    </form>
  )
}
