import SkillBadge from './SkillBadge'
import MatchScore from './MatchScore'

export default function JobCard({ job, rec, onSave, sample = false }) {
  const matched = new Set(rec?.matched_skills || [])
  return (
    <article className="card job-card">
      <div>
        <h3>{job.title}</h3>
        <div className="job-meta">
          {[job.company, job.location, job.job_type].filter(Boolean).join(' • ')}
        </div>
        <p>{job.description.length > 220 ? job.description.slice(0, 220) + '…' : job.description}</p>
        {job.skills?.length > 0 && (
          <div className="badges" aria-label="Required skills">
            {job.skills.map((s) => (
              <SkillBadge key={s} name={s} variant={rec && !matched.has(s) ? 'missing' : ''} />
            ))}
          </div>
        )}
        {rec?.explanation && (
          <div className="why"><strong>Why this fits: </strong>{rec.explanation}</div>
        )}
        {onSave && !sample && (
          <button className="btn small secondary" style={{ marginTop: '.8rem' }} onClick={() => onSave(job)}>
            {job.saved ? 'Saved ✓' : 'Save job'}
          </button>
        )}
      </div>
      {rec && <MatchScore score={rec.score} />}
    </article>
  )
}
