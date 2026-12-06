import React, {useEffect, useRef, useState} from 'react';
import {createRoot} from 'react-dom/client';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import {CarFront, MessageSquare, FileText, LogOut, UploadCloud, Send, Trash2, ShieldCheck, Sparkles, Menu, X, LoaderCircle, Plus, ChevronRight} from 'lucide-react';
import './styles.css';

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';
function App(){
  const [token,setToken]=useState(localStorage.getItem('hyundai_token')||'');
  const [email,setEmail]=useState(localStorage.getItem('hyundai_email')||'');
  const [mode,setMode]=useState('login'), [authEmail,setAuthEmail]=useState(''), [password,setPassword]=useState('');
  const [page,setPage]=useState('chat'), [docs,setDocs]=useState([]), [messages,setMessages]=useState([]), [knowledge,setKnowledge]=useState({count:0,sources:[]});
  const [question,setQuestion]=useState(''), [busy,setBusy]=useState(false), [uploading,setUploading]=useState(false), [error,setError]=useState('');
  const [mobileNav,setMobileNav]=useState(false), [drag,setDrag]=useState(false);
  const endRef=useRef(null); const fileRef=useRef(null);
  const headers=()=>({'Authorization':`Bearer ${token}`});
  async function request(path, options={}) {
    const res=await fetch(API+path,{...options,headers:{...headers(),...(options.headers||{})}});
    const body=await res.json().catch(()=>({detail:'Unexpected server response'}));
    if(!res.ok) throw new Error(body.detail||'Request failed'); return body;
  }
  async function authenticate(e){
    e.preventDefault(); setError('');
    try {const data=await fetch(`${API}/api/auth/${mode}`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:authEmail,password})}).then(async r=>{let b=await r.json();if(!r.ok)throw Error(b.detail||'Authentication failed');return b;});
      localStorage.setItem('hyundai_token',data.access_token);localStorage.setItem('hyundai_email',data.email);setToken(data.access_token);setEmail(data.email);
    }catch(err){setError(err.message)}
  }
  function logout(){localStorage.removeItem('hyundai_token');localStorage.removeItem('hyundai_email');setToken('');setEmail('');setMessages([]);setDocs([])}
  async function loadDocs(){try{setDocs(await request('/api/documents'))}catch(e){setError(e.message)}}
  async function loadKnowledge(){try{setKnowledge(await request('/api/knowledge'))}catch(e){setKnowledge({count:0,sources:[]})}}
  useEffect(()=>{if(token){loadDocs();loadKnowledge()}},[token]);
  useEffect(()=>{endRef.current?.scrollIntoView({behavior:'smooth'})},[messages,busy]);
  async function upload(files){
    if(!files?.length)return;setUploading(true);setError('');
    for(const file of files){const fd=new FormData();fd.append('file',file);try{await request('/api/documents',{method:'POST',body:fd})}catch(e){setError(e.message)}}
    await loadDocs();setUploading(false);setPage('library');
  }
  async function removeDoc(id){try{await request(`/api/documents/${id}`,{method:'DELETE'});loadDocs()}catch(e){setError(e.message)}}
  async function send(q=question){
    const value=q.trim();if(!value||busy)return;setQuestion('');setPage('chat');
    setMessages(m=>[...m,{role:'user',content:value}]);setBusy(true);setError('');
    try{const data=await request('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:value})});
      setMessages(m=>[...m,{role:'assistant',content:data.answer,sources:data.sources||[]}]);
    }catch(e){setMessages(m=>[...m,{role:'assistant',content:`I couldn't complete that request: ${e.message}`}])}
    setBusy(false);
  }
  if(!token)return <div className="auth-shell"><div className="auth-art"><div className="brand"><span className="brand-mark">H</span><span>HYUNDAI <small>INTELLIGENCE</small></span></div><div className="auth-copy"><span className="eyebrow">YOUR AUTOMOTIVE COMPANION</span><h1>Know every detail.<br/><i>Choose with confidence.</i></h1><p>Explore Hyundai brochures, compare variants and find the vehicle that fits your life — with answers grounded in official documents.</p><div className="auth-points"><span><ShieldCheck size={17}/> Brochure-grounded answers</span><span><Sparkles size={17}/> Document-based guidance</span></div></div><div className="auth-car">H</div><small className="legal">Independent product information assistant · Not an official Hyundai service</small></div><div className="auth-panel"><div className="auth-form"><div className="mobile-brand">H <b>HYUNDAI INTELLIGENCE</b></div><span className="eyebrow">WELCOME</span><h2>{mode==='login'?'Sign in to continue':'Create your account'}</h2><p className="muted">Access your personal Hyundai brochure workspace.</p><form onSubmit={authenticate}><label>Email address</label><input type="email" value={authEmail} onChange={e=>setAuthEmail(e.target.value)} placeholder="you@example.com" required/><label>Password</label><input type="password" value={password} onChange={e=>setPassword(e.target.value)} placeholder="At least 8 characters" minLength="8" required/><button className="primary full" type="submit">{mode==='login'?'Sign in':'Create account'} <ChevronRight size={17}/></button></form>{error&&<div className="error">{error}</div>}<p className="switch">{mode==='login'?"New here?":"Already have an account?"} <button onClick={()=>{setMode(mode==='login'?'register':'login');setError('')}}>{mode==='login'?'Create account':'Sign in'}</button></p><div className="secure"><ShieldCheck size={15}/> Your documents are private to your account</div></div></div></div>;
  const prompts=['List the key features of the Hyundai Alcazar','Compare Alcazar and Creta','What are the differences between Alcazar variants?','Help me choose between i20 and Aura'];
  return <div className="app-shell">
    <aside className={`sidebar ${mobileNav?'show':''}`}><div className="side-brand"><span className="brand-mark">H</span><span>HYUNDAI<small>INTELLIGENCE</small></span><button className="close-nav" onClick={()=>setMobileNav(false)}><X/></button></div>
      <div className="workspace-label">WORKSPACE</div><button className={`nav-item ${page==='chat'?'active':''}`} onClick={()=>{setPage('chat');setMobileNav(false)}}><MessageSquare size={18}/> Vehicle Guide</button><button className={`nav-item ${page==='library'?'active':''}`} onClick={()=>{setPage('library');setMobileNav(false)}}><FileText size={18}/> Brochure library <span className="count">{docs.length}</span></button>
      <div className="side-bottom"><div className="privacy"><ShieldCheck size={16}/><span><b>Private workspace</b><small>Your uploaded brochures are only visible to you.</small></span></div><div className="user-row"><div className="avatar">{email[0]?.toUpperCase()}</div><span className="user-email">{email}</span><button title="Sign out" onClick={logout}><LogOut size={17}/></button></div></div>
    </aside>
    {mobileNav&&<div className="scrim" onClick={()=>setMobileNav(false)}/>}
    <main className="main"><header className="topbar"><button className="menu-btn" onClick={()=>setMobileNav(true)}><Menu/></button><div className="crumb">HYUNDAI <span>/</span> {page==='chat'?'VEHICLE GUIDE':'DOCUMENT LIBRARY'}</div><div className="top-right"><span className="online-dot"/> RAG ENGINE ACTIVE</div></header>
    {error&&<div className="toast-error" onClick={()=>setError('')}>{error} <X size={14}/></div>}
    {page==='library'?<section className="library-page"><div className="page-heading"><div><span className="eyebrow">KNOWLEDGE BASE</span><h1>Your brochure library</h1><p className="muted">Upload official Hyundai brochures to power accurate, source-backed answers.</p></div><button className="primary" onClick={()=>fileRef.current?.click()}><Plus size={17}/> Add brochures</button></div>
      <div className={`upload-zone ${drag?'drag':''}`} onDragOver={e=>{e.preventDefault();setDrag(true)}} onDragLeave={()=>setDrag(false)} onDrop={e=>{e.preventDefault();setDrag(false);upload(e.dataTransfer.files)}} onClick={()=>fileRef.current?.click()}><div className="upload-icon"><UploadCloud size={24}/></div><b>{uploading?'Processing brochure…':'Drop PDF brochures here'}</b><span>or click to browse · PDF only · up to 25 MB each</span><input ref={fileRef} type="file" accept="application/pdf,.pdf" multiple hidden onChange={e=>upload(e.target.files)}/></div>
      <div className="section-title"><div><h3>Hyundai official knowledge</h3><p>{knowledge.count} shared reference passages · available to every signed-in user</p></div><span className="table-note">OFFICIAL REFERENCE</span></div><div className="doc-row"><div className="doc-name"><div className="pdf-icon"><ShieldCheck size={18}/></div><span><b>Hyundai India ALCAZAR official brochure</b><small>Shared reference · not a private upload</small></span></div><span>Alcazar</span><span>Hyundai India</span><span><i className="status ready"/>Indexed</span><a className="icon-btn" href="https://www.hyundai.com/content/dam/hyundai/in/en/data/brochure/alcazar.pdf" target="_blank" rel="noreferrer" title="Open official brochure"><FileText size={17}/></a></div><div className="section-title"><div><h3>Uploaded documents</h3><p>{docs.length} {docs.length===1?'document':'documents'} in your library</p></div><span className="table-note">STATUS UPDATES AFTER INDEXING</span></div>
      <div className="doc-table"><div className="doc-head"><span>DOCUMENT</span><span>VEHICLE MODEL</span><span>UPLOAD DATE</span><span>STATUS</span><span></span></div>
      {docs.map(d=><div className="doc-row" key={d.id}><div className="doc-name"><div className="pdf-icon"><FileText size={18}/></div><span><b>{d.filename}</b><small>PDF brochure</small></span></div><span>{d.vehicle_model}</span><span>{new Date(d.uploaded_at).toLocaleDateString()}</span><span><i className={`status ${d.status}`}/>{d.status==='ready'?'Indexed':d.status==='failed'?'Failed':'Processing'}</span><button className="icon-btn" title="Delete document" onClick={()=>removeDoc(d.id)}><Trash2 size={17}/></button>{d.error&&<div className="doc-error">{d.error}</div>}</div>)}
      {!docs.length&&<div className="empty-docs"><FileText size={28}/><b>No brochures yet</b><span>Add a PDF to start building your Hyundai knowledge base.</span></div>}</div>
      <div className="library-foot"><ShieldCheck size={16}/> Each brochure is processed into searchable passages and kept within your account.</div>
    </section>:<section className="chat-page"><div className="chat-head"><div><span className="eyebrow">PERSONAL AUTOMOTIVE CONSULTANT</span><h1>What would you like to know?</h1><p className="muted">Ask about features, variants, comparisons or the right Hyundai for your needs.</p></div><div className="assistant-orb"><Sparkles size={25}/></div></div>
      {!messages.length?<div className="welcome-area"><div className="welcome-card"><div className="welcome-icon"><CarFront size={25}/></div><span className="eyebrow">LET'S FIND YOUR ANSWER</span><h2>Hyundai, made clear.</h2><p>I'll search Hyundai's shared official reference and your private uploaded brochures, and show the sources for the information I find.</p><div className="prompt-grid">{prompts.map(p=><button key={p} onClick={()=>send(p)}>{p}<ChevronRight size={16}/></button>)}</div>{!docs.some(d=>d.status==='ready')&&<div className="upload-nudge"><ShieldCheck size={17}/> Hyundai shared reference is available now. Upload your own brochures for additional private sources.</div>}</div></div>:<div className="conversation">{messages.map((m,i)=><div className={`message ${m.role}`} key={i}><div className="message-avatar">{m.role==='assistant'?<Sparkles size={16}/>:email[0]?.toUpperCase()}</div><div className="message-body"><span className="speaker">{m.role==='assistant'?'HYUNDAI ASSISTANT':'YOU'}</span><div className="message-content"><ReactMarkdown remarkPlugins={[remarkGfm]}>{m.content}</ReactMarkdown></div>{m.sources?.length>0&&<div className="sources"><b>Sources used</b>{m.sources.map((s,j)=><span key={j}><FileText size={13}/>{s.source_type==='official_shared'?'Hyundai official reference':s.filename}{s.page?` · p. ${s.page}`:''}</span>)}</div>}</div></div>)}{busy&&<div className="message assistant"><div className="message-avatar"><Sparkles size={16}/></div><div className="thinking"><LoaderCircle size={17}/> Searching Hyundai references and your brochures…</div></div>}<div ref={endRef}/></div>}
      <div className="composer-wrap"><div className="composer"><textarea rows="1" value={question} onChange={e=>setQuestion(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send()}}} placeholder="Ask about Hyundai features, variants, safety…"/><button className="send-btn" disabled={!question.trim()||busy} onClick={()=>send()}><Send size={17}/></button></div><div className="composer-note">Answers use Hyundai's shared official reference and your private uploaded brochures. Unsupported details are clearly identified.</div></div>
    </section>}
    </main>
  </div>
}
createRoot(document.getElementById('root')).render(<App/>);
