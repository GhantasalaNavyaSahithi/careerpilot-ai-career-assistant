import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { jobService, profileService, recommendationService, resumeService } from '../services'
import { errorMessage } from '../services/api'
import { fmtDate } from '../utils/format'
import ErrorMessage from '../components/ErrorMessage'
import LoadingSpinner from '../components/LoadingSpinner'
import JobCard from '../components/JobCard'

export default function Dashboard() {
  const { user } = useAuth()
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  const load = async () => {
    setError('')
    try {
      const [profile, recs, jobs] = await Promise.all([
        profileService.get(),
        recommendationService.list({ limit: 3 }),
        jobService.search({ limit: 3 }),
      ])
      const resume = await resumeService.latest().catch(() => null) // 404 = none yet
      setData({ profile, recs, jobs, resume })
    } catch (err) {
      setError(errorMessage(err))
    }
  }
  useEffect(() => { load() }, [])

  if (error) return <ErrorMessage message={error} onRetry={load} />
  if (!data) return <LoadingSpinner />
  const { profile, recs, jobs, resume } = data

  return (
    <>
      <div className="page-head">
        <h1 style={{ fontSize: '2rem' }}>Welcome, {user.full_name.split(' ')[0]}</h1>
        <p>Here is where your job search stands.</p>
      </div>

      <div className="grid">
        <div className="card">
          <h3>Profile completion</h3>
          <div className="stat">{profile.completion}%</div>
          <div className="progress" aria-hidden="true"><div style={{ width: `${profile.completion}%` }} /></div>
          <p style={{ marginTop: '.75rem' }}><Link to="/profile">Complete your profile</Link></p>
        </div>
        <div className="card">
          <h3>Resume</h3>
          {resume ? (
            <>
              <p><strong>{resume.filename}</strong></p>
              <p className="muted">
                {resume.status === 'confirmed' ? 'Reviewed and saved to your profile' : 'Waiting for your review'} · uploaded {fmtDate(resume.created_at)}
              </p>
              {resume.status !== 'confirmed' && <Link to="/resume">Review extracted details</Link>}
            </>
          ) : (
            <>
              <p className="muted">No resume uploaded yet.</p>
              <Link to="/resume" className="btn small">Upload resume</Link>
            </>
          )}
        </div>
        <div className="card">
          <h3>Skills on your profile</h3>
          <div className="stat">{profile.skills.length}</div>
          <p className="muted">{jobs.total} job listing{jobs.total === 1 ? '' : 's'} available to match</p>
        </div>
      </div>

      <h2 style={{ marginTop: '2rem' }}>Top matches</h2>
      {recs.length === 0 ? (
        <div className="card empty">
          <h3>No matches yet</h3>
          <p>Matches appear once jobs are listed and your profile has skills.</p>
          <Link to="/jobs" className="btn small secondary">Browse or add jobs</Link>
        </div>
      ) : (
        recs.map((r) => <JobCard key={r.job.id} job={r.job} rec={r} />)
      )}

      <h2 style={{ marginTop: '2rem' }}>Recent activity</h2>
      <div className="card">
        {!resume && jobs.items.length === 0 && <p className="muted">Nothing yet. Upload a resume or add a job to get started.</p>}
        {resume && <p>Resume “{resume.filename}” uploaded on {fmtDate(resume.created_at)}.</p>}
        {jobs.items.map((j) => (
          <p key={j.id}>New listing: <strong>{j.title}</strong> at {j.company} ({fmtDate(j.created_at)})</p>
        ))}
      </div>
    </>
  )
}
