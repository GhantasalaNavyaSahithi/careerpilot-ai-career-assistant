import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { jobService, recommendationService } from '../services'
import { errorMessage } from '../services/api'
import ErrorMessage from '../components/ErrorMessage'
import LoadingSpinner from '../components/LoadingSpinner'
import JobCard from '../components/JobCard'

export default function Recommendations() {
  const [recs, setRecs] = useState(null)
  const [error, setError] = useState('')
  const [aiExplain, setAiExplain] = useState(false)

  const load = async (ai = aiExplain) => {
    setRecs(null); setError('')
    try { setRecs(await recommendationService.list({ limit: 15, ai_explanations: ai })) }
    catch (err) { setError(errorMessage(err)); setRecs([]) }
  }
  useEffect(() => { load(false) }, []) // eslint-disable-line

  const save = async (job) => {
    try {
      const { saved } = await jobService.toggleSave(job.id)
      setRecs((rs) => rs.map((r) => (r.job.id === job.id ? { ...r, job: { ...r.job, saved } } : r)))
    } catch (err) { setError(errorMessage(err)) }
  }

  return (
    <>
      <div className="page-head">
        <h1 style={{ fontSize: '2rem' }}>Recommended jobs</h1>
        <p>Ranked by how well your skills and profile fit each listing.</p>
      </div>
      <label style={{ display: 'flex', gap: '.5rem', alignItems: 'center', marginBottom: '1rem' }}>
        <input type="checkbox" style={{ width: 'auto' }} checked={aiExplain}
          onChange={(e) => { setAiExplain(e.target.checked); load(e.target.checked) }} />
        Write explanations with AI (needs a Gemini key on the server)
      </label>
      <ErrorMessage message={error} onRetry={() => load()} />
      {recs === null && <LoadingSpinner label="Finding matches" />}
      {recs?.length === 0 && !error && (
        <div className="card empty">
          <h3>No recommendations yet</h3>
          <p>Add skills to your profile and make sure jobs are listed.</p>
          <Link to="/resume" className="btn small">Upload resume</Link>{' '}
          <Link to="/jobs" className="btn small secondary">Add jobs</Link>
        </div>
      )}
      {recs?.map((r) => <JobCard key={r.job.id} job={r.job} rec={r} onSave={save} />)}
    </>
  )
}
