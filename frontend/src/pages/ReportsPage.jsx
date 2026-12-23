import React, { useEffect, useState } from 'react';
import { Download, FileBarChart2, Plus } from 'lucide-react';
import { api, formatBytes } from '../services/api';

export default function ReportsPage() {
  const [projects, setProjects] = useState([]);
  const [reports, setReports] = useState([]);
  const [projectId, setProjectId] = useState('');
  const [title, setTitle] = useState('');
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState('');
  const [msg, setMsg] = useState('');

  const load = async () => {
    try {
      const [p, r] = await Promise.all([api.getProjects(), api.getReports()]);
      setProjects(p);
      setReports(r);
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleGenerate = async (e) => {
    e.preventDefault();
    setGenerating(true);
    setError('');
    setMsg('');
    try {
      const created = await api.generateReport({
        project_id: projectId ? Number(projectId) : null,
        report_title: title.trim() || null,
      });
      setMsg(`PDF Report "${created.report_filename}" generated successfully.`);
      setTitle('');
      load();
    } catch (err) {
      setError(err.message);
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div>
      {error && <div className="banner banner-danger">{error}</div>}
      {msg && <div className="banner banner-success">{msg}</div>}

      <div className="card" style={{ marginBottom: 20 }}>
        <div className="card-header">
          <div>
            <h3 className="card-title"><FileBarChart2 size={18} color="#1d4ed8" /> Generate Executive PDF Report</h3>
            <p className="card-subtitle">
              Built with ReportLab — includes project details, progress, budget, materials, labour, delay risk &amp; recommendations
            </p>
          </div>
        </div>

        <form onSubmit={handleGenerate} className="form-grid-3" style={{ alignItems: 'end' }}>
          <div className="form-group">
            <label className="form-label">Select Scope / Project</label>
            <select className="form-select" value={projectId} onChange={(e) => setProjectId(e.target.value)}>
              <option value="">All Projects (Portfolio Report)</option>
              {projects.map((p) => (
                <option key={p.id} value={p.id}>{p.project_code} — {p.name}</option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label className="form-label">Custom Report Title (Optional)</label>
            <input
              className="form-input"
              placeholder="e.g., Q4 Executive Site Review"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
            />
          </div>
          <div className="form-group">
            <button type="submit" className="btn btn-primary" disabled={generating}>
              {generating ? <><span className="spinner" /> Generating PDF...</> : <><Plus size={16} /> Generate PDF Report</>}
            </button>
          </div>
        </form>
      </div>

      <div className="card">
        <div className="card-header"><h3 className="card-title">Generated Reports ({reports.length})</h3></div>
        {reports.length === 0 ? (
          <div className="empty-state">No PDF reports generated yet. Use the form above to generate your first ReportLab PDF.</div>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Report Title</th>
                  <th>Filename</th>
                  <th>Size</th>
                  <th>Generated At</th>
                  <th>Download</th>
                </tr>
              </thead>
              <tbody>
                {reports.map((r) => (
                  <tr key={r.id}>
                    <td style={{ fontWeight: 600 }}>{r.report_title}</td>
                    <td style={{ fontSize: 12, color: 'var(--text-muted)' }}>{r.report_filename}</td>
                    <td>{formatBytes(r.file_size_bytes)}</td>
                    <td style={{ fontSize: 12 }}>{new Date(r.generated_at).toLocaleString()}</td>
                    <td>
                      <a
                        className="btn btn-secondary btn-sm"
                        href={r.download_url}
                        target="_blank"
                        rel="noreferrer"
                      >
                        <Download size={14} /> Download PDF
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
