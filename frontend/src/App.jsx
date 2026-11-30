import { useEffect, useState } from 'react'
const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export default function App() {
  const [docs, setDocs] = useState([])
  const [convs, setConvs] = useState([])
  const [convId, setConvId] = useState(null)
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const load = async () => {
    try {
      const [d, c] = await Promise.all([
        fetch(`${API}/api/documents`).then(r => r.json()),
        fetch(`${API}/api/conversations`).then(r => r.json()),
      ])
      setDocs(d); setConvs(c)
      if (c.length && !convId) setConvId(c[0].id)
    } catch { setError('Backend not running — start it on port 8000 (see README).') }
  }
  useEffect(() => { load() }, [])

  const newChat = async () => {
    const r = await fetch(`${API}/api/conversations`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: 'New chat' }) })
    const data = await r.json(); setConvId(data.id); load()
  }
  const upload = async (e) => {
    const file = e.target.files[0]; if (!file) return
    const fd = new FormData(); fd.append('file', file)
    await fetch(`${API}/api/documents/upload`, { method: 'POST', body: fd }); load()
  }
  const ask = async (e) => {
    e.preventDefault(); if (!question.trim()) return
    let id = convId
    if (!id) { const r = await fetch(`${API}/api/conversations`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: question.slice(0, 40) }) }); id = (await r.json()).id; setConvId(id) }
    setLoading(true); setError('')
    const r = await fetch(`${API}/api/conversations/${id}/chat`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question }) })
    if (!r.ok) setError('Chat failed — is the backend running?')
    setQuestion(''); setLoading(false); load()
  }
  const active = convs.find(c => c.id === convId)
  return (
    <div className="app">
      <h1>AI RAG Chatbot</h1>
      <p>Upload a document (.txt / .md), then ask questions grounded in it. Works offline in demo mode; set a Gemini/OpenAI key for generated answers.</p>
      {error && <div className="card">{error}</div>}
      <div className="card">
        <strong>1. Upload knowledge</strong>
        <div className="row"><input type="file" accept=".txt,.md" onChange={upload} /></div>
        <p>Try <code>backend/sample-faq.txt</code>. Uploaded: {docs.map(d => d.filename).join(', ') || 'none yet'}</p>
      </div>
      <div className="card">
        <strong>2. Chat</strong>
        <div className="row"><button onClick={newChat}>+ New chat</button>
          <select value={convId || ''} onChange={e => setConvId(Number(e.target.value))}>
            {convs.map(c => <option key={c.id} value={c.id}>{c.title} (#{c.id})</option>)}
          </select></div>
        {active?.messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}><strong>{m.role}:</strong> {m.content}
            {m.sources && <div className="source">Sources: chunks {m.sources}</div>}</div>
        ))}
        <form onSubmit={ask}>
          <input value={question} onChange={e => setQuestion(e.target.value)} placeholder="e.g. What is the refund policy?" />
          <button disabled={loading}>{loading ? 'Thinking…' : 'Ask'}</button>
        </form>
      </div>
    </div>
  )
}
