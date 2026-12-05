import { useRef, useState } from 'react'
import LoadingSpinner from './LoadingSpinner'

const MAX_MB = 5

export default function ResumeUpload({ onUpload, uploading }) {
  const inputRef = useRef(null)
  const [drag, setDrag] = useState(false)
  const [error, setError] = useState('')

  const handle = (file) => {
    setError('')
    if (!file) return
    if (!file.name.toLowerCase().endsWith('.pdf')) return setError('Please choose a PDF file.')
    if (file.size > MAX_MB * 1024 * 1024) return setError(`File is larger than ${MAX_MB} MB.`)
    onUpload(file)
  }

  if (uploading) return <LoadingSpinner label="Reading your resume" />

  return (
    <div>
      <div
        className={`dropzone ${drag ? 'drag' : ''}`}
        role="button" tabIndex={0}
        onClick={() => inputRef.current.click()}
        onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && inputRef.current.click()}
        onDragOver={(e) => { e.preventDefault(); setDrag(true) }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); handle(e.dataTransfer.files[0]) }}
      >
        <strong>Drop your resume here</strong>
        <p className="muted">or click to choose a PDF (max {MAX_MB} MB)</p>
        <input ref={inputRef} type="file" accept="application/pdf" hidden onChange={(e) => handle(e.target.files[0])} />
      </div>
      {error && <p className="alert" role="alert" style={{ marginTop: '.75rem' }}>{error}</p>}
    </div>
  )
}
