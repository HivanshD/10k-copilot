import React, { useState } from 'react'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function QnA(){
  const [company, setCompany] = useState('ACME')
  const [year, setYear] = useState(2024)
  const [q, setQ] = useState('What are the main supply chain risks?')
  const [res, setRes] = useState(null)
  const ask = async () => {
    const r = await fetch(`${API}/ask`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({question:q, company, year, k:5})})
    setRes(await r.json())
  }
  return (
    <div className="card">
      <h3>Q&A</h3>
      <div style={{display:'flex', gap:8, flexWrap:'wrap'}}>
        <input value={company} onChange={e=>setCompany(e.target.value)} placeholder="Company"/>
        <input value={year} onChange={e=>setYear(parseInt(e.target.value||'0'))} placeholder="Year" type="number"/>
      </div>
      <textarea value={q} onChange={e=>setQ(e.target.value)} />
      <button onClick={ask}>Ask</button>
      {res && (
        <div style={{marginTop:8}}>
          <div><b>Answer</b></div>
          <div>{res.answer}</div>
          <div style={{marginTop:6}}><b>Citations</b></div>
          <ul>
            {res.citations.map((c,i)=>(
              <li key={i}><span className="pill">p.{c.page}</span> <span className="cite">{c.snippet}...</span></li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

function Risks(){
  const [company, setCompany] = useState('ACME')
  const [year, setYear] = useState(2024)
  const [items, setItems] = useState([])
  const run = async () => {
    const r = await fetch(`${API}/risks/new?company=${company}&year=${year}`)
    const data = await r.json()
    setItems(data.new_risks || [])
  }
  return (
    <div className="card">
      <h3>New risks (semantic diff)</h3>
      <div style={{display:'flex', gap:8, flexWrap:'wrap'}}>
        <input value={company} onChange={e=>setCompany(e.target.value)} placeholder="Company"/>
        <input value={year} onChange={e=>setYear(parseInt(e.target.value||'0'))} placeholder="Year" type="number"/>
        <button onClick={run}>Detect</button>
      </div>
      <ul>{items.map((x,i)=>(<li key={i}><span className="pill">p.{x.page}</span> <span className="cite">{x.text}</span></li>))}</ul>
    </div>
  )
}

function Upload(){
  const [company, setCompany] = useState('ACME')
  const [year, setYear] = useState(2024)
  const [file, setFile] = useState(null)
  const upload = async () => {
    const fd = new FormData()
    fd.append('company', company)
    fd.append('year', year)
    fd.append('file', file)
    await fetch(`${API}/ingest/pdf`, {method:'POST', body: fd})
    alert('Ingested')
  }
  return (
    <div className="card">
      <h3>Upload 10-K PDF</h3>
      <div style={{display:'flex', gap:8, flexWrap:'wrap'}}>
        <input value={company} onChange={e=>setCompany(e.target.value)} placeholder="Company"/>
        <input value={year} onChange={e=>setYear(parseInt(e.target.value||'0'))} placeholder="Year" type="number"/>
      </div>
      <input type="file" accept="application/pdf" onChange={e=>setFile(e.target.files?.[0]||null)}/>
      <button disabled={!file} onClick={upload}>Ingest</button>
    </div>
  )
}

export default function App(){
  return (
    <div>
      <header>
        <h2>10K Copilot</h2>
        <a href={`${API}/docs`} target="_blank">API docs</a>
      </header>
      <main>
        <div className="grid">
          <QnA />
          <Risks />
        </div>
        <div style={{marginTop:16}}>
          <Upload />
        </div>
      </main>
    </div>
  )
}
