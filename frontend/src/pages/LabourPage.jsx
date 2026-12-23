import React, { useCallback, useEffect, useState } from 'react';
import { CheckCircle2, Plus, Trash2, X } from 'lucide-react';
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
import { api, formatINR } from '../services/api';
import StatusBadge from '../components/StatusBadge';

export default function LabourPage() {
  const [workers, setWorkers] = useState([]);
  const [stats, setStats] = useState(null);
  const [projects, setProjects] = useState([]);
  const [modalOpen, setModalOpen] = useState(false);
  const [msg, setMsg] = useState('');
  const [error, setError] = useState('');
  const [form, setForm] = useState({
    worker_code: '',
    full_name: '',
    category: 'Mason',
    phone: '',
    daily_wage: 850,
    availability_status: 'Available',
    skill_level: 'Skilled',
    assigned_project_id: '',
  });

  const load = useCallback(async () => {
    try {
      const [w, s, p] = await Promise.all([
        api.getWorkers(),
        api.getLabourStats(),
        api.getProjects(),
      ]);
      setWorkers(w);
      setStats(s);
      setProjects(p);
    } catch (err) {
      setError(err.message);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleAddWorker = async (e) => {
    e.preventDefault();
    setError('');
    try {
      await api.createWorker({
        ...form,
        daily_wage: Number(form.daily_wage),
        assigned_project_id: form.assigned_project_id ? Number(form.assigned_project_id) : null,
      });
      setModalOpen(false);
      setMsg('Worker added to directory.');
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleMark = async (worker, status) => {
    setError('');
    try {
      const today = new Date().toISOString().slice(0, 10);
      await api.markAttendance({
        worker_id: worker.id,
        project_id: worker.assigned_project_id,
        attendance_date: today,
        status,
        hours_worked: status === 'Present' ? 8 : status === 'Half-Day' ? 4 : 0,
      });
      setMsg(`Marked ${worker.full_name} as ${status} for today (${today}).`);
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (w) => {
    if (!window.confirm(`Remove worker "${w.full_name}"?`)) return;
    try {
      await api.deleteWorker(w.id);
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      {error && <div className="banner banner-danger">{error}</div>}
      {msg && <div className="banner banner-success"><CheckCircle2 size={16} /> <span>{msg}</span></div>}

      {stats && (
        <div className="grid-kpi">
          <div className="stat-card">
            <span className="stat-label">Total Workers</span>
            <div className="stat-value">{stats.total_workers}</div>
          </div>
          <div className="stat-card">
            <span className="stat-label">Assigned to Sites</span>
            <div className="stat-value" style={{ color: '#1d4ed8' }}>{stats.assigned}</div>
          </div>
          <div className="stat-card">
            <span className="stat-label">Available Pool</span>
            <div className="stat-value" style={{ color: '#059669' }}>{stats.available}</div>
          </div>
          <div className="stat-card">
            <span className="stat-label">7-Day Wage Payroll</span>
            <div className="stat-value">{formatINR(stats.payroll_last_7_days)}</div>
          </div>
        </div>
      )}

      {stats && (
        <div className="grid-2" style={{ marginBottom: 20 }}>
          <div className="card">
            <div className="card-header"><h3 className="card-title">7-Day Attendance Trend</h3></div>
            <div style={{ width: '100%', height: 240 }}>
              <ResponsiveContainer>
                <BarChart data={stats.attendance_trend}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="Present" fill="#10b981" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="HalfDay" name="Half-Day" fill="#f59e0b" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="Absent" fill="#ef4444" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card">
            <div className="card-header"><h3 className="card-title">Workers by Trade Category</h3></div>
            <div style={{ width: '100%', height: 240 }}>
              <ResponsiveContainer>
                <BarChart data={stats.category_distribution}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Bar dataKey="count" name="Workers" fill="#1d4ed8" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}

      <div className="toolbar">
        <div />
        <button className="btn btn-primary" onClick={() => {
          setForm({ ...form, worker_code: `WRK-${String(110 + workers.length + 1)}` });
          setModalOpen(true);
        }}>
          <Plus size={17} /> Add Worker
        </button>
      </div>

      <div className="card">
        <div className="card-header">
          <h3 className="card-title">Workforce Directory &amp; Today&apos;s Attendance</h3>
        </div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Code &amp; Name</th>
                <th>Category / Skill</th>
                <th>Daily Wage</th>
                <th>Phone</th>
                <th>Status</th>
                <th>Mark Today</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {workers.map((w) => (
                <tr key={w.id}>
                  <td>
                    <div style={{ fontWeight: 600 }}>{w.full_name}</div>
                    <div style={{ fontSize: 11.5, color: 'var(--primary)' }}>{w.worker_code}</div>
                  </td>
                  <td>
                    <div>{w.category}</div>
                    <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>{w.skill_level}</div>
                  </td>
                  <td>{formatINR(w.daily_wage)}/day</td>
                  <td>{w.phone || '-'}</td>
                  <td><StatusBadge status={w.availability_status} /></td>
                  <td>
                    <div style={{ display: 'flex', gap: 5, flexWrap: 'wrap' }}>
                      <button className="btn btn-secondary btn-sm" onClick={() => handleMark(w, 'Present')}>Present</button>
                      <button className="btn btn-secondary btn-sm" onClick={() => handleMark(w, 'Half-Day')}>Half</button>
                      <button className="btn btn-danger btn-sm" onClick={() => handleMark(w, 'Absent')}>Absent</button>
                    </div>
                  </td>
                  <td>
                    <button className="btn btn-ghost btn-sm" onClick={() => handleDelete(w)}><Trash2 size={14} /></button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {modalOpen && (
        <div className="modal-backdrop">
          <div className="modal-card">
            <div className="card-header">
              <h3 className="card-title">Register New Worker</h3>
              <button className="btn btn-ghost btn-sm" onClick={() => setModalOpen(false)}><X size={18} /></button>
            </div>
            <form onSubmit={handleAddWorker} className="form-grid">
              <div className="form-group">
                <label className="form-label">Worker Code</label>
                <input className="form-input" required value={form.worker_code} onChange={(e) => setForm({ ...form, worker_code: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Full Name</label>
                <input className="form-input" required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Labour Category</label>
                <select className="form-select" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                  <option>Mason</option><option>Bar Bender</option><option>Carpenter</option>
                  <option>Electrician</option><option>Plumber</option><option>Painter</option>
                  <option>Welder</option><option>Helper</option><option>Site Supervisor</option>
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Skill Level</label>
                <select className="form-select" value={form.skill_level} onChange={(e) => setForm({ ...form, skill_level: e.target.value })}>
                  <option>Unskilled</option><option>Semi-Skilled</option><option>Skilled</option><option>Supervisor</option>
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Daily Wage (INR)</label>
                <input className="form-input" type="number" min="0" required value={form.daily_wage} onChange={(e) => setForm({ ...form, daily_wage: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Phone</label>
                <input className="form-input" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Availability</label>
                <select className="form-select" value={form.availability_status} onChange={(e) => setForm({ ...form, availability_status: e.target.value })}>
                  <option>Available</option><option>Assigned</option><option>On Leave</option>
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Assign to Project</label>
                <select className="form-select" value={form.assigned_project_id} onChange={(e) => setForm({ ...form, assigned_project_id: e.target.value })}>
                  <option value="">Unassigned</option>
                  {projects.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
                </select>
              </div>
              <div className="form-group full" style={{ flexDirection: 'row', justifyContent: 'flex-end', gap: 10 }}>
                <button type="button" className="btn btn-secondary" onClick={() => setModalOpen(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary">Save Worker</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
