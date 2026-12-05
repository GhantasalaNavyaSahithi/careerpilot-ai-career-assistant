export default function LoadingSpinner({ label = 'Loading…' }) {
  return (
    <div role="status" aria-live="polite">
      <div className="spinner" />
      <span style={{ position: 'absolute', left: '-9999px' }}>{label}</span>
    </div>
  )
}
