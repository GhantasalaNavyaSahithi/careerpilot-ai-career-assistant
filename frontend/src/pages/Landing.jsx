import { Link } from 'react-router-dom'
import JobCard from '../components/JobCard'
import Footer from '../components/Footer'

const SAMPLE_JOB = {
  id: 0, title: 'Junior Backend Developer', company: 'Example Co', location: 'Hyderabad', job_type: 'internship',
  description: 'Build and maintain REST APIs with Python and PostgreSQL alongside a small product team.',
  skills: ['python', 'postgresql', 'docker'],
}
const SAMPLE_REC = {
  score: 72, matched_skills: ['python', 'postgresql'], missing_skills: ['docker'],
  explanation: 'You already have 2 of the 3 skills this role asks for. Skills to build: docker.',
}

const FEATURES = [
  ['Resume reading', 'Upload a PDF and review the skills, education and experience we find before anything is saved.'],
  ['Matches with reasons', 'Every recommended job shows a score, the skills you have and the ones you still need.'],
  ['Career assistant', 'Ask what to learn next, or which listed jobs fit you, and get answers based on your profile.'],
]

export default function Landing() {
  return (
    <div>
      <nav className="public-nav">
        <Link to="/" className="brand">🧭 CareerPilot</Link>
        <div style={{ display: 'flex', gap: '.5rem' }}>
          <Link to="/login" className="btn secondary">Log in</Link>
          <Link to="/register" className="btn">Get started</Link>
        </div>
      </nav>
      <section className="hero">
        <div>
          <h1>See how you match a job before you apply.</h1>
          <p className="lead">CareerPilot reads your resume, compares it with real job listings, and tells you which skills you have and which to build next.</p>
          <div className="hero-actions">
            <Link to="/register" className="btn">Get started</Link>
            <Link to="/login" className="btn secondary">Log in</Link>
          </div>
        </div>
        <div>
          <div className="sample-tag">Sample card with example data</div>
          <JobCard job={SAMPLE_JOB} rec={SAMPLE_REC} sample />
        </div>
      </section>
      <section className="features">
        <div className="grid">
          {FEATURES.map(([title, text]) => (
            <div className="card" key={title}><h3>{title}</h3><p className="muted">{text}</p></div>
          ))}
        </div>
      </section>
      <Footer />
    </div>
  )
}
