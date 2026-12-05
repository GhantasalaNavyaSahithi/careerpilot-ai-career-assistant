import { useEffect, useState } from 'react'
import { resumeService } from '../services'
import { errorMessage } from '../services/api'
import ErrorMessage from '../components/ErrorMessage'
import LoadingSpinner from '../components/LoadingSpinner'
import ResumeUpload from '../components/ResumeUpload'
import SkillEditor from '../components/SkillEditor'

export default function ResumePage() {
  const [resume, setResume] = useState(undefined) // undefined = loading, null = none
  const [uploading, setUploading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)
  const [skills, setSkills] = useState([])
  const [education, setEducation] = useState([])
  const [experience, setExperience] = useState([])

  const hydrate = (r) => {
    setResume(r)
    const p = r?.parsed_data
    setSkills(p ? [...p.explicit_skills, ...p.inferred_skills] : [])
    setEducation(p?.education || [])
    setExperience(p?.experience || [])
  }

  useEffect(() => {
    resumeService.latest().then(hydrate).catch((err) => {
      if (err.response?.status === 404) hydrate(null)
      else { setError(errorMessage(err)); hydrate(null) }
    })
  }, [])

  const upload = async (file) => {
    setError(''); setSaved(false); setUploading(true)
    try { hydrate(await resumeService.upload(file)) }
    catch (err) { setError(errorMessage(err)) }
    finally { setUploading(false) }
  }

  const confirm = async () => {
    setError(''); setSaving(true)
    try {
      hydrate(await resumeService.confirm(resume.id, { skills, education, experience }))
      setSaved(true)
    } catch (err) { setError(errorMessage(err)) }
    finally { setSaving(false) }
  }

  if (resume === undefined) return <LoadingSpinner />
  const inferred = resume?.parsed_data?.inferred_skills || []

  return (
    <>
      <div className="page-head">
        <h1 style={{ fontSize: '2rem' }}>Resume</h1>
        <p>Upload a PDF, check what we found, then save it to your profile.</p>
      </div>
      <ErrorMessage message={error} />
      {saved && <div className="notice" role="status">Saved to your profile.</div>}

      <ResumeUpload onUpload={upload} uploading={uploading} />

      {resume && !uploading && (
        <div style={{ marginTop: '1.5rem' }}>
          <p className="muted">File: <strong>{resume.filename}</strong> · {resume.status === 'confirmed' ? 'reviewed' : 'needs review'}</p>

          <div className="card">
            <h2>Skills</h2>
            {inferred.length > 0 && <p className="muted">Amber skills were inferred from your experience, not written in your resume. Remove any that aren’t true.</p>}
            <SkillEditor skills={skills} onChange={setSkills} inferred={inferred} />
          </div>

          <div className="card">
            <h2>Education</h2>
            {education.length === 0 && <p className="muted">No education found. You can add it on your profile page.</p>}
            {education.map((e, i) => (
              <p key={i}>
                <strong>{e.institution}</strong>{[e.degree, e.field_of_study].filter(Boolean).length ? ` — ${[e.degree, e.field_of_study].filter(Boolean).join(', ')}` : ''}
                {e.end_year ? ` (${e.end_year})` : ''}{' '}
                <button className="btn small danger" onClick={() => setEducation(education.filter((_, x) => x !== i))}>Remove</button>
              </p>
            ))}
          </div>

          <div className="card">
            <h2>Experience</h2>
            {experience.length === 0 && <p className="muted">No experience found. You can add it on your profile page.</p>}
            {experience.map((e, i) => (
              <p key={i}>
                <strong>{e.title}</strong> at {e.company}{e.start_date ? ` (${e.start_date} – ${e.end_date || 'present'})` : ''}{' '}
                <button className="btn small danger" onClick={() => setExperience(experience.filter((_, x) => x !== i))}>Remove</button>
              </p>
            ))}
          </div>

          <button className="btn" style={{ marginTop: '1rem' }} onClick={confirm} disabled={saving}>
            {saving ? 'Saving…' : 'Save to profile'}
          </button>
        </div>
      )}
    </>
  )
}
