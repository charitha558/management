import React, { useCallback, useEffect, useState } from 'react';
import { Plus } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../services/api';

export default function ProgressPage() {
  const [projects, setProjects] = useState([]);
  const [selectedId, setSelectedId] = useState('');
  const [entries, setEntries] = useState([]);
  const [error, setError] = useState('');
  const [msg, setMsg] = useState('');
  const [form, setForm] = useState({
    phase_name: '',
    milestone_date: new Date().toISOString().slice(0, 10),
    planned_progress: 60,
    actual_progress: 55,
    completed_activities: '',
    pending_activities: '',
    remarks: '',
  });

  useEffect(() => {
    api.getProjects().then((list) => {
      setProjects(list);
      if (list.length > 0) setSelectedId(String(list[0].id));
    }).catch((err) => setError(err.message));
  }, []);

  const loadProgress = useCallback(async () => {
    if (!selectedId) return;
    try {
      const data = await api.getProjectProgress(selectedId);
      setEntries(data);
    } catch (err) {
      setError(err.message);
    }
  }, [selectedId]);

  useEffect(() => {
    loadProgress();
  }, [loadProgress]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setMsg('');
    try {
      await api.addProgress({
        project_id: Number(selectedId),
        ...form,
        planned_progress: Number(form.planned_progress),
        actual_progress: Number(form.actual_progress),
      });
      setMsg('Progress milestone saved and overall project percentage recalculated.');
      setForm({
        phase_name: '',
        milestone_date: new Date().toISOString().slice(0, 10),
        planned_progress: 60,
        actual_progress: 55,
        completed_activities: '',
        pending_activities: '',
        remarks: '',
      });
      const updatedProjects = await api.getProjects();
      setProjects(updatedProjects);
      loadProgress();
    } catch (err) {
      setError(err.message);
    }
  };

  const selectedProject = projects.find((p) => String(p.id) === String(selectedId));
  const avgPlanned = entries.length ? (entries.reduce((s, e) => s + e.planned_progress, 0) / entries.length).toFixed(1) : 0;
  const avgActual = entries.length ? (entries.reduce((s, e) => s + e.actual_progress, 0) / entries.length).toFixed(1) : 0;

  return (
    <div>
      <div className="toolbar">
        <div className="toolbar-group">
          <label className="form-label">Select Project:</label>
          <select className="form-select" style={{ minWidth: 280 }} value={selectedId} onChange={(e) => setSelectedId(e.target.value)}>
            {projects.map((p) => (
              <option key={p.id} value={p.id}>{p.project_code} — {p.name}</option>
            ))}
          </select>
        </div>
        {selectedProject && (
          <span className="badge badge-blue">Overall Completion: {selectedProject.progress_pct}%</span>
        )}
      </div>

      {error && <div className="banner banner-danger">{error}</div>}
      {msg && <div className="banner banner-success">{msg}</div>}

      <div className="grid-3" style={{ marginBottom: 20 }}>
        <div className="stat-card">
          <span className="stat-label">Average Planned Progress</span>
          <div className="stat-value">{avgPlanned}%</div>
          <div className="progress-track"><div className="progress-fill" style={{ width: `${avgPlanned}%`, background: '#93c5fd' }} /></div>
        </div>
        <div className="stat-card">
          <span className="stat-label">Average Actual Progress</span>
          <div className="stat-value">{avgActual}%</div>
          <div className="progress-track"><div className="progress-fill" style={{ width: `${avgActual}%` }} /></div>
        </div>
        <div className="stat-card">
          <span className="stat-label">Variance (Actual − Planned)</span>
          <div className="stat-value" style={{ color: Number(avgActual) >= Number(avgPlanned) ? '#059669' : '#dc2626' }}>
            {(Number(avgActual) - Number(avgPlanned)).toFixed(1)}%
          </div>
          <div className="stat-foot">{entries.length} milestone phase(s) logged</div>
        </div>
      </div>

      <div className="grid-2-1" style={{ marginBottom: 20 }}>
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Planned vs Actual Phase Progress</h3>
          </div>
          <div style={{ width: '100%', height: 290 }}>
            {entries.length === 0 ? (
              <div className="empty-state">No milestones recorded for this project yet.</div>
            ) : (
              <ResponsiveContainer>
                <BarChart data={entries}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="phase_name" tick={{ fontSize: 11 }} />
                  <YAxis domain={[0, 100]} unit="%" />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="planned_progress" name="Planned %" fill="#93c5fd" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="actual_progress" name="Actual %" fill="#1d4ed8" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="card-title"><Plus size={17} /> Log Progress Update</h3>
          </div>
          <form onSubmit={handleSubmit} style={{ display: 'grid', gap: 12 }}>
            <div className="form-group">
              <label className="form-label">Phase / Milestone Name</label>
              <input className="form-input" required placeholder="e.g., Floor 9 Slab Pouring" value={form.phase_name} onChange={(e) => setForm({ ...form, phase_name: e.target.value })} />
            </div>
            <div className="form-grid">
              <div className="form-group">
                <label className="form-label">Planned %</label>
                <input className="form-input" type="number" min="0" max="100" required value={form.planned_progress} onChange={(e) => setForm({ ...form, planned_progress: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Actual %</label>
                <input className="form-input" type="number" min="0" max="100" required value={form.actual_progress} onChange={(e) => setForm({ ...form, actual_progress: e.target.value })} />
              </div>
            </div>
            <div className="form-group">
              <label className="form-label">Completed Activities</label>
              <input className="form-input" value={form.completed_activities} onChange={(e) => setForm({ ...form, completed_activities: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Pending Activities</label>
              <input className="form-input" value={form.pending_activities} onChange={(e) => setForm({ ...form, pending_activities: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Remarks</label>
              <input className="form-input" value={form.remarks} onChange={(e) => setForm({ ...form, remarks: e.target.value })} />
            </div>
            <button type="submit" className="btn btn-primary btn-block">Update Progress</button>
          </form>
        </div>
      </div>

      <div className="card">
        <div className="card-header"><h3 className="card-title">Milestone Breakdown</h3></div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Phase</th>
                <th>Planned</th>
                <th>Actual</th>
                <th>Completed Activities</th>
                <th>Pending Activities</th>
                <th>Remarks</th>
              </tr>
            </thead>
            <tbody>
              {entries.map((e) => (
                <tr key={e.id}>
                  <td style={{ fontWeight: 600 }}>{e.phase_name}</td>
                  <td>{e.planned_progress}%</td>
                  <td><strong>{e.actual_progress}%</strong></td>
                  <td>{e.completed_activities || '-'}</td>
                  <td>{e.pending_activities || '-'}</td>
                  <td>{e.remarks || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
