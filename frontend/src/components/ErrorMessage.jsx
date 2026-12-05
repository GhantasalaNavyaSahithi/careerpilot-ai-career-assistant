export default function ErrorMessage({ message, onRetry }) {
  if (!message) return null
  return (
    <div className="alert" role="alert">
      {message}{' '}
      {onRetry && (
        <button className="btn small secondary" onClick={onRetry} style={{ marginLeft: '.5rem' }}>
          Try again
        </button>
      )}
    </div>
  )
}
