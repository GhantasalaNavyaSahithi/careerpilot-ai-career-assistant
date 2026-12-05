import { useEffect, useState } from 'react'
import { jobService } from '../services'
import { errorMessage } from '../services/api'
import { JOB_TYPES } from '../utils/format'
import ErrorMessage from '../components/ErrorMessage'
import LoadingSpinner from '../components/LoadingSpinner'
import JobCard from '../components/JobCard'

const EMPTY_FILTERS = { q: '', location: '', job_type: '', skills: '' }
const EMPTY_JOB = { title: '', company: '', location: '', job_type: '', description: '', skills: '' }

export default function JobSearch() {
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [job, setJob] = useState(EMPTY_JOB)
  const [posting, setPosting] = useState(false)

  const splitSkills = (s) => s.split(',').map((x) => x.trim()).filter(Boolean)

  const search = async (f = filters) => {
    setResult(null); setError('')
    const params = { limit: 30 }
    if (f.q) params.q = f.q
    if (f.location) params.location = f.location
    if (f.job_type) params.job_type = f.job_type
    if (f.skills) params.skills = splitSkills(f.skills)
    try { setResult(await jobService.search(params)) }
    catch (err) { setError(errorMessage(err)); setResult({ items: [], total: 0 }) }
  }
  useEffect(() => { search(EMPTY_FILTERS) }, []) // eslint-disable-line

  const save = async (j) => {
    try {
      const { saved } = await jobService.toggleSave(j.id)
      setResult((r) => ({ ...r, items: r.items.map((x) => (x.id === j.id ? { ...x, saved } : x)) }))
    } catch (err) { setError(errorMessage(err)) }
  }

  const post = async (e) => {
    e.preventDefault(); setPosting(true); setError('')
    try {
      await jobService.create({ ...job, skills: splitSkills(job.skills), location: job.location || null, job_type: job.job_type || null })
      setJob(EMPTY_JOB); setShowForm(false); search()
    } catch (err) { setError(errorMessage(err)) }
    finally { setPosting(false) }
  }

  const setF = (k) => (e) => setFilters({ ...filters, [k]: e.target.value })
  const setJ = (k) => (e) => setJob({ ...job, [k]: e.target.value })

  return (
    <>
      <div className="page-head">
        <h1 style={{ fontSize: '2rem' }}>Job search</h1>
        <p>Search the listings stored in CareerPilot.</p>
      </div>

      <form className="card" onSubmit={(e) => { e.preventDefault(); search() }}>
        <div className="row">
          <div className="field"><label htmlFor="q">Keyword</label><input id="q" value={filters.q} onChange={setF('q')} placeholder="Title, company or description" /></div>
          <div className="field"><label htmlFor="loc">Location</label><input id="loc" value={filters.location} onChange={setF('location')} /></div>
          <div className="field"><label htmlFor="jt">Job type</label>
            <select id="jt" value={filters.job_type} onChange={setF('job_type')}>
              <option value="">Any</option>
              {JOB_TYPES.map((t) => <option key={t}>{t}</option>)}
            </select>
          </div>
          <div className="field"><label htmlFor="sk">Skills</label><input id="sk" value={filters.skills} onChange={setF('skills')} placeholder="python, sql" /><span className="hint">Comma separated. Jobs must list all of them.</span></div>
        </div>
        <button className="btn">Search</button>{' '}
        <button type="button" className="btn secondary" onClick={() => { setFilters(EMPTY_FILTERS); search(EMPTY_FILTERS) }}>Clear</button>{' '}
        <button type="button" className="btn secondary" onClick={() => setShowForm((s) => !s)}>{showForm ? 'Cancel' : 'Add a job listing'}</button>
      </form>

      {showForm && (
        <form className="card" onSubmit={post}>
          <h2>Add a job listing</h2>
          <p className="muted">Only add real listings. They’re used for matching.</p>
          <div className="row">
            <div className="field"><label htmlFor="jtitle">Title</label><input id="jtitle" required minLength={2} value={job.title} onChange={setJ('title')} /></div>
            <div className="field"><label htmlFor="jco">Company</label><input id="jco" required value={job.company} onChange={setJ('company')} /></div>
          </div>
          <div className="row">
            <div className="field"><label htmlFor="jloc">Location</label><input id="jloc" value={job.location} onChange={setJ('location')} /></div>
            <div className="field"><label htmlFor="jtype">Job type</label>
              <select id="jtype" value={job.job_type} onChange={setJ('job_type')}><option value="">Not set</option>{JOB_TYPES.map((t) => <option key={t}>{t}</option>)}</select>
            </div>
          </div>
          <div className="field"><label htmlFor="jdesc">Description</label><textarea id="jdesc" required minLength={10} value={job.description} onChange={setJ('description')} /></div>
          <div className="field"><label htmlFor="jsk">Required skills</label><input id="jsk" value={job.skills} onChange={setJ('skills')} placeholder="python, sql" /><span className="hint">Leave empty to detect skills from the description.</span></div>
          <button className="btn" disabled={posting}>{posting ? 'Saving…' : 'Save listing'}</button>
        </form>
      )}

      <div style={{ marginTop: '1.5rem' }}>
        <ErrorMessage message={error} />
        {result === null && <LoadingSpinner label="Searching jobs" />}
        {result && result.items.length === 0 && !error && (
          <div className="card empty"><h3>No jobs found</h3><p>Try fewer filters, or add a listing.</p></div>
        )}
        {result && result.items.length > 0 && <p className="muted">{result.total} result{result.total === 1 ? '' : 's'}</p>}
        {result?.items.map((j) => <JobCard key={j.id} job={j} onSave={save} />)}
      </div>
    </>
  )
}
