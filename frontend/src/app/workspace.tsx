"use client";

import { FormEvent, useEffect, useRef, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL ?? (
  typeof window !== "undefined" && window.location.hostname === "localhost"
    ? "http://localhost:8000"
    : ""
);
type Source = { filename: string; page: number | string };
type Message = { role: "user" | "assistant"; content: string; sources?: Source[] };

export default function Home() {
  const [key, setKey] = useState("");
  const [savedKey, setSavedKey] = useState("");
  const [keySaved, setKeySaved] = useState(false);
  const [passages, setPassages] = useState(0);
  const [files, setFiles] = useState<FileList | null>(null);
  const [busy, setBusy] = useState(false);
  const [ready, setReady] = useState(false);
  const [notice, setNotice] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const chatEnd = useRef<HTMLDivElement>(null);

  async function refreshStatus() {
    try {
      const response = await fetch(`${API}/api/status`);
      const data = await response.json();
      setPassages(data.indexed_passages ?? 0);
      setKeySaved(Boolean(data.key_saved) || Boolean(sessionStorage.getItem("documind-gemini-key")));
    } catch {
      setNotice("Python API is offline. Start it with the command in README.md.");
    }
  }

  useEffect(() => {
    const browserKey = sessionStorage.getItem("documind-gemini-key") ?? "";
    setSavedKey(browserKey);
    setKeySaved(Boolean(browserKey));
    async function startFreshWorkspace() {
      try {
        const response = await fetch(`${API}/api/documents/clear`, { method: "POST" });
        if (!response.ok) throw new Error("Could not start a fresh document workspace.");
        setPassages(0);
        await refreshStatus();
      } catch {
        setNotice("Could not connect to the Python API. Start it with the command in README.md.");
      } finally {
        setReady(true);
      }
    }
    void startFreshWorkspace();
  }, []);
  useEffect(() => { chatEnd.current?.scrollIntoView({ behavior: "smooth" }); }, [messages, busy]);

  async function saveKey(event: FormEvent) {
    event.preventDefault();
    setBusy(true); setNotice("");
    try {
      sessionStorage.setItem("documind-gemini-key", key);
      setSavedKey(key);
      setKey("");
      setKeySaved(true);
      setNotice("Gemini key saved in this browser session.");
    } catch (error) { setNotice(error instanceof Error ? error.message : "Could not save key."); }
    finally { setBusy(false); }
  }

  async function indexFiles(event: FormEvent) {
    event.preventDefault();
    if (!files?.length) return;
    setBusy(true); setNotice("");
    try {
      const body = new FormData();
      Array.from(files).forEach((file) => body.append("files", file));
      const response = await fetch(`${API}/api/documents`, { method: "POST", body });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Indexing failed");
      setPassages(data.indexed_passages);
      setNotice(data.results.map((item: { filename: string; passages?: number; error?: string }) =>
        item.error ? `${item.filename}: ${item.error}` : `${item.filename}: indexed ${item.passages} passages`
      ).join(" · "));
      setFiles(null);
      const input = document.getElementById("pdf-upload") as HTMLInputElement | null;
      if (input) input.value = "";
    } catch (error) { setNotice(error instanceof Error ? error.message : "Indexing failed."); }
    finally { setBusy(false); }
  }

  async function ask(event: FormEvent) {
    event.preventDefault();
    const text = question.trim();
    if (!text || busy) return;
    const history = messages.map(({ role, content }) => ({ role, content }));
    setMessages((current) => [...current, { role: "user", content: text }]);
    setQuestion(""); setBusy(true); setNotice("");
    try {
      const response = await fetch(`${API}/api/ask`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: text, history, api_key: savedKey }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Could not answer that question");
      setMessages((current) => [...current, { role: "assistant", content: data.answer, sources: data.sources }]);
    } catch (error) {
      setMessages((current) => [...current, { role: "assistant", content: error instanceof Error ? error.message : "Request failed." }]);
    } finally { setBusy(false); }
  }

  return (
    <main className="shell">
      <aside className="sidebar">
        <div className="sidebar-head"><a className="brand" href="#"><span>documind<small>YOUR DOCUMENT LIBRARY</small></span></a><span className="byline">Made by Numaan Opai</span></div>
        <div className="side-section"><div className="section-label">KNOWLEDGE BASE</div>
          <form onSubmit={indexFiles} className="upload-card">
            <label htmlFor="pdf-upload" className="dropzone"><span className="upload-icon">↑</span><strong>Add PDF documents</strong><span>Choose one or more files</span></label>
            <input id="pdf-upload" type="file" accept="application/pdf,.pdf" multiple onChange={(e) => setFiles(e.target.files)} />
            {files?.length ? <div className="file-list">{Array.from(files).map((file) => <div key={file.name}>PDF · {file.name}</div>)}</div> : null}
            <button className="button button-primary full" type="submit" disabled={!files?.length || busy}>{busy ? "Working…" : "Index documents"}</button>
          </form>
          <div className="index-count"><span className="status-dot"/><span>Passages indexed</span><b>{passages}</b></div>
        </div>
        <form onSubmit={saveKey} className="key-card"><div className="section-label">GEMINI CONNECTION</div>
          <label htmlFor="gemini-key">API key</label><input id="gemini-key" type="password" value={key} onChange={(e) => setKey(e.target.value)} placeholder={keySaved ? "Key saved" : "Paste Gemini API key"} autoComplete="new-password" />
          <button className="button button-secondary full" type="submit" disabled={!key.trim() || busy}>{keySaved ? "Replace saved key" : "Save key privately"}</button>
          <p>Your key is saved only in this browser session.</p>
        </form>
        <div className="local-note"><span aria-hidden="true">●</span> This workspace starts with an empty index.</div>
      </aside>

      <section className="workspace">
        <header className="topbar"><div><div className="eyebrow">DOCUMENT WORKSPACE</div><h1>Ask your documents</h1><p>Documind searches your PDFs first, then answers using relevant pages and citations.</p></div><div className="topbar-meta"><div className="connection"><span className={keySaved ? "status-dot" : "status-dot muted"}/>{keySaved ? "Gemini connected" : "Add a Gemini key"}</div></div></header>
        {notice && <div className="notice" role="status">{notice}</div>}
        <div className="chat-area">
          {!messages.length ? <div className="empty-state"><div className="empty-icon" aria-hidden="true">D</div><h2>What would you like to know?</h2><p>Upload a PDF, then ask a question about its contents.</p><div className="suggestions">{["Summarize the key points", "What dates or deadlines are mentioned?", "What does the document say about…"].map((item) => <button type="button" key={item} onClick={() => setQuestion(item)}>{item}<span aria-hidden="true">↗</span></button>)}</div></div> : <div className="messages">{messages.map((message, i) => <article className={`message ${message.role}`} key={i}><div className="avatar" aria-hidden="true">{message.role === "assistant" ? "D" : "Y"}</div><div className="message-body"><div className="message-label">{message.role === "assistant" ? "DOCUMIND" : "YOU"}</div><p>{message.content}</p>{message.sources?.length ? <div className="sources" aria-label="Sources">{message.sources.map((source, j) => <span key={`${source.filename}-${source.page}-${j}`}>{source.filename} · page {source.page}</span>)}</div> : null}</div></article>)}{busy && <div className="thinking" role="status"><span/><span/><span/> Searching your documents…</div>}<div ref={chatEnd}/></div>}
        </div>
        <form className="ask-box" onSubmit={ask}><label className="sr-only" htmlFor="question-input">Ask a question about your PDFs</label><textarea id="question-input" value={question} onChange={(e) => setQuestion(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); e.currentTarget.form?.requestSubmit(); } }} placeholder={ready ? "Ask a question about your PDFs…" : "Preparing a fresh workspace…"} rows={2}/><div className="ask-bottom"><span>Answers use your indexed documents</span><button type="submit" className="button button-primary" disabled={!ready || !question.trim() || busy}>Ask Documind <span aria-hidden="true">↑</span></button></div></form>
      </section>
    </main>
  );
}
