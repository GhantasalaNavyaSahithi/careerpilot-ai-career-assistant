import ChatInterface from '../components/ChatInterface'

export default function Assistant() {
  return (
    <>
      <div className="page-head">
        <h1 style={{ fontSize: '2rem' }}>AI career assistant</h1>
        <p>Answers use your profile and the job listings in CareerPilot. Double-check anything important.</p>
      </div>
      <ChatInterface />
    </>
  )
}
