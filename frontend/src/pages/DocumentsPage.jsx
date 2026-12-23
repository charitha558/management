import React, { useEffect, useState } from 'react';
import { FileText, Search, Trash2, UploadCloud } from 'lucide-react';
import { api, formatBytes } from '../services/api';

export default function DocumentsPage() {
  const [docs, setDocs] = useState([]);
  const [selected, setSelected] = useState(null);
  const [question, setQuestion] = useState('');
  const [qaResult, setQaResult] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState('');

  const loadDocs = async () => {
    try {
      const list = await api.getDocuments();
      setDocs(list);
      if (list.length > 0 && !selected) setSelected(list[0]);
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    loadDocs();
  }, []);

  const handleUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setError('');
    try {
      const fd = new FormData();
      fd.append('file', file);
      const doc = await api.uploadDocument(fd);
      await loadDocs();
      setSelected(doc);
      setQaResult(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const handleAsk = async (e) => {
    e.preventDefault();
    if (!selected) return;
    setAsking(true);
    setError('');
    try {
      const res = await api.analyzeDocument({ document_id: selected.id, question });
      setQaResult(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setAsking(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this uploaded document?')) return;
    try {
      await api.deleteDocument(id);
      if (selected?.id === id) setSelected(null);
      loadDocs();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      {error && <div className="banner banner-danger">{error}</div>}

      <div className="grid-2-1">
        <div style={{ display: 'grid', gap: 20 }}>
          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title"><FileText size={18} color="#1d4ed8" /> Upload Construction Document</h3>
                <p className="card-subtitle">PDF text extraction (PyMuPDF) → chunking → TF-IDF vector search → summary &amp; Q&amp;A</p>
              </div>
            </div>
            <label className="dropzone" style={{ display: 'block' }}>
              <input type="file" accept=".pdf,.txt,.md,.csv" onChange={handleUpload} style={{ display: 'none' }} disabled={uploading} />
              <UploadCloud size={32} color="#2563eb" style={{ marginBottom: 8 }} />
              <div style={{ fontWeight: 600, fontSize: 14 }}>
                {uploading ? 'Extracting text, chunking & indexing...' : 'Click to upload PDF, TXT, MD, or CSV report/bill'}
              </div>
              <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 4 }}>
                Supports construction contracts, BOQs, site reports, and invoices
              </div>
            </label>
          </div>

          {selected && (
            <div className="card">
              <div className="card-header">
                <div>
                  <h3 className="card-title">{selected.original_filename}</h3>
                  <p className="card-subtitle">
                    {selected.page_count} page(s) · {selected.chunk_count} searchable chunks · {formatBytes(selected.file_size_bytes)}
                  </p>
                </div>
                <span className="badge badge-blue">{selected.analysis_mode}</span>
              </div>

              <div style={{ marginBottom: 18 }}>
                <h4 style={{ margin: '0 0 8px', fontSize: 13.5 }}>Document Summary</h4>
                <div style={{ background: 'var(--surface-alt)', border: '1px solid var(--border)', borderRadius: 10, padding: 14, fontSize: 13.5, lineHeight: 1.6, whiteSpace: 'pre-wrap' }}>
                  {selected.summary || 'No summary generated yet.'}
                </div>
              </div>

              {selected.key_details && (
                <div style={{ marginBottom: 18 }}>
                  <h4 style={{ margin: '0 0 8px', fontSize: 13.5 }}>Extracted Project Hints</h4>
                  <div className="form-grid">
                    <div>
                      <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-muted)' }}>Amounts Mentioned</div>
                      <div style={{ fontSize: 13 }}>{selected.key_details.amounts_mentioned?.join(', ') || 'None detected'}</div>
                    </div>
                    <div>
                      <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-muted)' }}>Dates Mentioned</div>
                      <div style={{ fontSize: 13 }}>{selected.key_details.dates_mentioned?.join(', ') || 'None detected'}</div>
                    </div>
                    <div style={{ gridColumn: '1 / -1' }}>
                      <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-muted)', marginBottom: 4 }}>Construction Keywords</div>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                        {(selected.key_details.construction_keywords || []).map((kw) => (
                          <span key={kw} className="badge badge-slate">{kw}</span>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              )}

              <form onSubmit={handleAsk} style={{ display: 'flex', gap: 10 }}>
                <input
                  className="form-input"
                  placeholder="Ask a question about this document (e.g., What is the total bill amount?)"
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                />
                <button type="submit" className="btn btn-primary" disabled={asking}>
                  {asking ? <span className="spinner" /> : <Search size={16} />} Ask
                </button>
              </form>

              {qaResult && (
                <div style={{ marginTop: 16, padding: 14, borderRadius: 12, background: '#eff6ff', border: '1px solid #bfdbfe' }}>
                  <div style={{ fontSize: 11.5, fontWeight: 700, color: '#1e40af', marginBottom: 6 }}>
                    {qaResult.analysis_mode}
                  </div>
                  <div style={{ fontSize: 13.5, lineHeight: 1.6, whiteSpace: 'pre-wrap' }}>{qaResult.answer}</div>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="card" style={{ height: 'fit-content' }}>
          <div className="card-header"><h3 className="card-title">Uploaded Library ({docs.length})</h3></div>
          {docs.length === 0 ? (
            <div className="empty-state">No documents uploaded yet.</div>
          ) : (
            <div style={{ display: 'grid', gap: 10 }}>
              {docs.map((d) => (
                <div
                  key={d.id}
                  onClick={() => { setSelected(d); setQaResult(null); }}
                  style={{
                    border: `1px solid ${selected?.id === d.id ? '#2563eb' : 'var(--border)'}`,
                    background: selected?.id === d.id ? '#eff6ff' : '#fff',
                    borderRadius: 10,
                    padding: 12,
                    cursor: 'pointer',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    gap: 8,
                  }}
                >
                  <div style={{ minWidth: 0 }}>
                    <div style={{ fontWeight: 600, fontSize: 13, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {d.original_filename}
                    </div>
                    <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>
                      {d.page_count} pg · {d.chunk_count} chunks
                    </div>
                  </div>
                  <button
                    className="btn btn-ghost btn-sm"
                    onClick={(ev) => { ev.stopPropagation(); handleDelete(d.id); }}
                    title="Delete"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
