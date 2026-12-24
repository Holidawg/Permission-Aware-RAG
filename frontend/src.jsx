import React, {useState, useRef, useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import FluxLines from './FluxLines'
import './style.css'

const paths = {
  lock: 'M5 10h14v12H5z M7 10V7a5 5 0 0 1 10 0v3',
  logo: 'M2 10 7 4h10l5 6H2ZM4 14h16M5 18h14',
  user: 'M4 21a8 8 0 0 1 16 0M17 7a5 5 0 1 1-10 0 5 5 0 1 1 10 0',
  exit: 'M10 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h5M10 12h11m-5-5 5 5-5 5',
  send: 'M12 20V4m-7 7 7-7 7 7',
  star: 'M10 4Q11 12 19 13Q11 14 10 22Q9 14 1 13Q9 12 10 4ZM19 1v6m-3-3h6'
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
    <FluxLines
      colors={["#002cee","#3b82f6","#ffffff"]}
      glow={2}
      rimWidth={0.2}
      lineWidth={1}
      flowDirection="down"
      mouseInteraction
      clickSwirl
      fluidity={0.09}
    />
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

function Chat({session:{token, role}, leave}) {
  const [items, setItems] = useState([])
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
    <header>dayglint.<button aria-label="Sign out" title="Sign out" onClick={logout} disabled={closing}><Icon name="exit"/></button></header>
    <div className="role"><Icon name="user"/>Role: {({employee:'Employee',engineer:'Engineer',hr:'HR'})[role]}</div>
    <section ref={log} aria-label="Conversation" aria-live="polite">
      <h1>How can I help?</h1>
      {!items.length && <button className="suggest" onClick={()=>setDraft('When is the winter recharge?')}>When is the winter recharge?</button>}
      {items.map(({question,answer,error},i)=><article key={i}>
        <p className="question">{question}</p>
        <strong><Icon name="star"/>Dayglint AI</strong>
        {error ? <p role="alert">{error}</p> : answer ? <Answer text={answer}/> : <p className="wait">Searching your documents…</p>}
      </article>)}
    </section>
    <form className="composer" onSubmit={send}>
      <input aria-label="Ask Dayglint" placeholder="Ask Dayglint…" value={draft} onChange={e=>setDraft(e.target.value)}/>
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
