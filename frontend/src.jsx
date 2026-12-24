import React, {useState, useRef, useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import SignalOrb from './SignalOrb'
import FluxLines from './FluxLines'
import './style.css'

const paths = {
  lock: 'M5 10h14v12H5z M7 10V7a5 5 0 0 1 10 0v3',
  logo: 'M2 10 7 4h10l5 6H2ZM4 14h16M5 18h14',
  user: 'M4 21a8 8 0 0 1 16 0M17 7a5 5 0 1 1-10 0 5 5 0 1 1 10 0',
  exit: 'M10 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h5M10 12h11m-5-5 5 5-5 5',
  send: 'M12 20V4m-7 7 7-7 7 7',
  sun: 'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0Z M12 2v2 M12 20v2 M2 12h2 M20 12h2 M5 5l1.4 1.4 M17.6 17.6 19 19 M5 19l1.4-1.4 M17.6 6.4 19 5'
}
function Icon({name}) {
  return <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.8"><path d={paths[name]}/></svg>
}

async function api(path, token, data, signal) {
  const headers = {}
  if (token) headers.Authorization = 'Bearer ' + token
  if (data) headers['Content-Type'] = 'application/json'
  let res
  try {
    res = await fetch('/'+path, {method: path === 'me' ? 'GET' : 'POST',
      headers, body: JSON.stringify(data), signal, cache:'no-store'})
  } catch {
    throw new Error('Could not reach Dayglint. Check your connection and try again.')
  }
  if (!res.ok) {
    const message = {
      401: path === 'login' ? 'Check your work email and password.' : 'Your session expired. Please sign in again.',
      403: 'No workspace role assigned. Contact your administrator.',
      429: 'Too many requests. Please wait a moment and try again.',
      422: 'Please check your details and try again.'
    }[res.status] || 'Dayglint is unavailable. Please try again.'
    throw Object.assign(new Error(message), {status:res.status})
  }
  if (res.status !== 204) return res.json()
}

function Background() {
  return <FluxLines
      colors={["#002cee","#3b82f6","#ffffff"]}
      glow={2}
      rimWidth={0.2}
      lineWidth={1}
      flowDirection="down"
      mouseInteraction
      clickSwirl
      fluidity={0.09}
    />
}

function Login({enter, notice}) {
  const [error, setError] = useState(notice)
  const [busy, setBusy] = useState(false)
  async function submit(e) {
    e.preventDefault()
    if (busy) return
    const form = new FormData(e.currentTarget)
    setBusy(true)
    setError('')
    let token
    try {
      const login = await api('login', null, Object.fromEntries(form))
      token = login.access_token
      const {role} = await api('me', token)
      enter({token, role})
    } catch (err) {
      if (token) api('logout', token).catch(()=>{})
      setError(err.message)
      setBusy(false)
    }
  }
  return <main className="login">
    <Background/>
    <span className="version">v1.0.0</span>
    <form onSubmit={submit}>
      <h1>dayglintRAG</h1>
      <p>Internal Knowledge System</p>
      <input aria-label="Work email" name="email" type="email" autoComplete="username" placeholder="username@dayglint.com" required/>
      <input aria-label="Password" name="password" type="password" autoComplete="current-password" placeholder="password" required/>
      <button className="primary" disabled={busy}>{busy ? 'AUTHENTICATING…' : 'AUTHENTICATE'}</button>
      {error && <p role="alert">{error}</p>}
      <footer><Icon name="lock"/>Authorized Personnel Only</footer>
    </form>
  </main>
}

function Answer({text}) {
  const pattern = /\[((?:GEN|ENG|HR)-\d+)\]/g
  const sources = [...new Set(Array.from(text.matchAll(pattern), m=>m[1]))]
  return <>
    <p>{text.replace(pattern,'').replace(/ +([.,])/g,'$1').trim()}</p>
    {sources.length > 0 && <div className="sources">{sources.length===1?'Source':'Sources'}: {sources.join(', ')}</div>}
  </>
}

const prompts = [
  'What is Lantern?',
  'When is the winter recharge?',
  'Summarize our privacy principles.',
  'What did we learn from customer research?',
  'How do we escalate a customer issue?'
]

function Chat({session:{token, role}, leave}) {
  const [items, setItems] = useState([])
  const [expanded, setExpanded] = useState(false)
  const [draft, setDraft] = useState('')
  const [pending, setPending] = useState(false)
  const [closing, setClosing] = useState(false)
  const log = useRef(null)
  const controller = useRef(null)
  useEffect(()=>{log.current.scrollTop = log.current.scrollHeight},[items])
  async function logout() {
    setClosing(true)
    controller.current?.abort()
    try { await api('logout', token); leave('') }
    catch { leave('Signed out here. Server logout could not be confirmed.') }
  }
  async function send(e) {
    e.preventDefault()
    const question = draft.trim()
    if (!question || pending || closing) return
    setDraft('')
    setPending(true)
    setItems([...items, {question}])
    controller.current = new AbortController()
    try {
      const {answer} = await api('chat',token,{question},controller.current.signal)
      setItems([...items, {question,answer}])
    } catch (err) {
      if (err.status === 401 || err.status === 403) return leave(err.message)
      setItems([...items, {question,error:err.message}])
    } finally { setPending(false) }
  }
  return <main className="chat">
    <header>
      <Icon name="sun"/>dayglintRAG
      <button aria-label="Sign out" title="Sign out" onClick={logout} disabled={closing}><Icon name="exit"/></button>
    </header>
    <section ref={log} aria-label="Conversation" aria-live="polite">
      {!items.length && <div className="welcome">
        <SignalOrb state="listening" size={124} ariaLabel="Ready for a question" color="#2852f5" highlight="#7ec9ff"/>
        <h1>What would you like to know<br/>about Dayglint?</h1>
        <div className="prompts">
          {prompts.slice(0, expanded ? prompts.length : 3).map(prompt =>
            <button key={prompt} className="suggest" onClick={()=>setDraft(prompt)}>{prompt}</button>
          )}
          <button className="more" aria-expanded={expanded} onClick={()=>setExpanded(!expanded)}>
            {expanded ? 'Show less' : 'Show more'}
          </button>
        </div>
      </div>}
      {items.map(({question,answer,error},i)=><article key={i}>
        <p className="question">{question}</p>
        <strong>{pending && i === items.length-1 ? <SignalOrb state="thinking" size={42}/> : <Icon name="sun"/>}Dayglint AI</strong>
        {error ? <p role="alert">{error}</p> : answer ? <Answer text={answer}/> : <p className="wait">Thinking…</p>}
      </article>)}
    </section>
    <form className="composer" onSubmit={send}>
      <input aria-label="Ask Dayglint" placeholder="Ask Dayglint…" value={draft} onChange={e=>setDraft(e.target.value)}/>
      <span className="role"><Icon name="user"/>Role: {({employee:'Employee',engineer:'Engineer',hr:'HR'})[role]}</span>
      <button aria-label="Send question" disabled={!draft.trim() || pending || closing}><Icon name="send"/></button>
    </form>
  </main>
}

function App() {
  const [session, setSession] = useState(null)
  const [notice, setNotice] = useState('')
  return session ? <Chat session={session} leave={msg=>{setNotice(msg);setSession(null)}}/> :
    <Login enter={setSession} notice={notice}/>
}
createRoot(document.getElementById('root')).render(<App/>)
