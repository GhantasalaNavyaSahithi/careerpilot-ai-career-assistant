import { useEffect, useRef, useState } from 'react'
import { assistantService } from '../services'
import { errorMessage } from '../services/api'
import ErrorMessage from './ErrorMessage'

const SUGGESTIONS = [
  'What skills should I learn for my target role?',
  'Find jobs that match my profile',
  'How can I improve my resume?',
]

export default function ChatInterface() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [sessionId, setSessionId] = useState(null)
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')
  const endRef = useRef(null)

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages, sending])

  const send = async (text) => {
    const message = text.trim()
    if (!message || sending) return
    setError('')
    setMessages((m) => [...m, { role: 'user', content: message }])
    setInput('')
    setSending(true)
    try {
      const res = await assistantService.chat(message, sessionId)
      setSessionId(res.session_id)
      setMessages((m) => [...m, { role: 'assistant', content: res.reply.content }])
    } catch (err) {
      setError(errorMessage(err))
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="card chat" style={{ padding: 0 }}>
      <div className="chat-log" aria-live="polite">
        {messages.length === 0 && (
          <div className="empty">
            <h3>Ask anything about your career</h3>
            <div className="chips" style={{ justifyContent: 'center' }}>
              {SUGGESTIONS.map((s) => (
                <button key={s} className="chip" onClick={() => send(s)}>{s}</button>
              ))}
            </div>
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.role}`}>{m.content}</div>
        ))}
        {sending && <div className="bubble assistant muted">Thinking…</div>}
        <div ref={endRef} />
      </div>
      <div style={{ padding: '0 .75rem' }}><ErrorMessage message={error} /></div>
      <form className="chat-form" onSubmit={(e) => { e.preventDefault(); send(input) }}>
        <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Type your question…" maxLength={2000} aria-label="Message" />
        <button className="btn" disabled={sending || !input.trim()}>Send</button>
      </form>
    </div>
  )
}
