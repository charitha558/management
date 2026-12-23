import React, { useCallback, useEffect, useState } from 'react';
import { Pencil, Plus, Search, Trash2, X } from 'lucide-react';
import { api, formatINR } from '../services/api';
import StatusBadge from '../components/StatusBadge';

const EMPTY_FORM = {
  project_code: '',
  name: '',
  location: '',
  building_type: 'Commercial',
  floors: 4,
  area_sqft: 12000,
  start_date: new Date().toISOString().slice(0, 10),
  expected_completion_date: new Date(Date.now() + 180 * 86400000).toISOString().slice(0, 10),
  total_budget: 5000000,
  spent_budget: 0,
  manager_name: 'Priya Sharma',
  status: 'Ongoing',
  progress_pct: 0,
  description: '',
};

export default function ProjectsPage() {
  const [projects, setProjects] = useState([]);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('All');
  const [typeFilter, setTypeFilter] = useState('All');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);

  const loadProjects = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.getProjects({ search, status: statusFilter, building_type: typeFilter });
      setProjects(res);
      setError('');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [search, statusFilter, typeFilter]);

  useEffect(() => {
    loadProjects();
  }, [loadProjects]);

  const openCreate = () => {
    setEditing(null);
    setForm({ ...EMPTY_FORM, project_code: `CAI-2026-${String(projects.length + 10).padStart(3, '0')}` });
    setModalOpen(true);
  };

  const openEdit = (p) => {
    setEditing(p);
    setForm({
      project_code: p.project_code,
      name: p.name,
      location: p.location,
      building_type: p.building_type,
      floors: p.floors,
      area_sqft: p.area_sqft,
      start_date: p.start_date,
      expected_completion_date: p.expected_completion_date,
      total_budget: p.total_budget,
      spent_budget: p.spent_budget,
      manager_name: p.manager_name,
      status: p.status,
      progress_pct: p.progress_pct,
      description: p.description || '',
    });
    setModalOpen(true);
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError('');
    try {
      const payload = {
        ...form,
        floors: Number(form.floors),
        area_sqft: Number(form.area_sqft),
        total_budget: Number(form.total_budget),
        spent_budget: Number(form.spent_budget),
        progress_pct: Number(form.progress_pct),
      };
      if (editing) {
        const { project_code, ...updatePayload } = payload;
        await api.updateProject(editing.id, updatePayload);
      } else {
        await api.createProject(payload);
      }
      setModalOpen(false);
      loadProjects();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (p) => {
    if (!window.confirm(`Delete project "${p.name}"? This cannot be undone.`)) return;
    try {
      await api.deleteProject(p.id);
      loadProjects();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <div className="toolbar">
        <div className="toolbar-group">
          <div style={{ position: 'relative', minWidth: 240 }}>
            <Search size={16} style={{ position: 'absolute', left: 11, top: '50%', transform: 'translateY(-50%)', color: '#64748b' }} />
            <input
              className="form-input"
              style={{ paddingLeft: 34 }}
              placeholder="Search name, ID, location..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <select className="form-select" style={{ width: 150 }} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="All">All Statuses</option>
            <option value="Planned">Planned</option>
            <option value="Ongoing">Ongoing</option>
            <option value="Delayed">Delayed</option>
            <option value="Completed">Completed</option>
            <option value="On Hold">On Hold</option>
          </select>
          <select className="form-select" style={{ width: 165 }} value={typeFilter} onChange={(e) => setTypeFilter(e.target.value)}>
            <option value="All">All Building Types</option>
            <option value="Residential">Residential</option>
            <option value="Commercial">Commercial</option>
            <option value="Industrial">Industrial</option>
            <option value="Institutional">Institutional</option>
            <option value="Infrastructure">Infrastructure</option>
          </select>
        </div>

        <button className="btn btn-primary" onClick={openCreate}>
          <Plus size={17} /> New Project
        </button>
      </div>

      {error && <div className="banner banner-danger">{error}</div>}

      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Construction Projects Portfolio</h3>
            <p className="card-subtitle">Showing {projects.length} project(s) from database</p>
          </div>
        </div>

        {loading ? (
          <div className="empty-state">Loading projects...</div>
        ) : projects.length === 0 ? (
          <div className="empty-state">No projects matched your filters. Create a new project to begin.</div>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Project ID &amp; Name</th>
                  <th>Location</th>
                  <th>Type / Floors</th>
                  <th>Timeline</th>
                  <th>Budget / Spent</th>
                  <th>Manager</th>
                  <th>Progress</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {projects.map((p) => (
                  <tr key={p.id}>
                    <td>
                      <div style={{ fontWeight: 700 }}>{p.name}</div>
                      <div style={{ fontSize: 11.5, color: 'var(--primary)' }}>{p.project_code}</div>
                    </td>
                    <td>{p.location}</td>
                    <td>
                      <div>{p.building_type}</div>
                      <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>{p.floors} floors · {Number(p.area_sqft).toLocaleString('en-IN')} sq.ft</div>
                    </td>
                    <td style={{ fontSize: 12 }}>
                      <div>{p.start_date}</div>
                      <div style={{ color: 'var(--text-muted)' }}>to {p.expected_completion_date}</div>
                    </td>
                    <td>
                      <div style={{ fontWeight: 600 }}>{formatINR(p.total_budget)}</div>
                      <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>Spent: {formatINR(p.spent_budget)}</div>
                    </td>
                    <td>{p.manager_name}</td>
                    <td style={{ minWidth: 110 }}>
                      <div style={{ fontSize: 12, fontWeight: 600, marginBottom: 4 }}>{p.progress_pct}%</div>
                      <div className="progress-track">
                        <div className="progress-fill" style={{ width: `${p.progress_pct}%` }} />
                      </div>
                    </td>
                    <td><StatusBadge status={p.status} /></td>
                    <td>
                      <div style={{ display: 'flex', gap: 6 }}>
                        <button className="btn btn-secondary btn-sm" onClick={() => openEdit(p)} title="Edit">
                          <Pencil size={14} />
                        </button>
                        <button className="btn btn-danger btn-sm" onClick={() => handleDelete(p)} title="Delete">
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {modalOpen && (
        <div className="modal-backdrop">
          <div className="modal-card">
            <div className="card-header" style={{ marginBottom: 16 }}>
              <h3 className="card-title">{editing ? 'Edit Project' : 'Create New Project'}</h3>
              <button className="btn btn-ghost btn-sm" onClick={() => setModalOpen(false)}><X size={18} /></button>
            </div>
            <form onSubmit={handleSave} className="form-grid">
              <div className="form-group">
                <label className="form-label">Project ID</label>
                <input className="form-input" value={form.project_code} disabled={!!editing} required onChange={(e) => setForm({ ...form, project_code: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Project Name</label>
                <input className="form-input" value={form.name} required onChange={(e) => setForm({ ...form, name: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Construction Location</label>
                <input className="form-input" value={form.location} required onChange={(e) => setForm({ ...form, location: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Building Type</label>
                <select className="form-select" value={form.building_type} onChange={(e) => setForm({ ...form, building_type: e.target.value })}>
                  <option>Residential</option>
                  <option>Commercial</option>
                  <option>Industrial</option>
                  <option>Institutional</option>
                  <option>Infrastructure</option>
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Number of Floors</label>
                <input className="form-input" type="number" min="1" value={form.floors} required onChange={(e) => setForm({ ...form, floors: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Area (sq.ft)</label>
                <input className="form-input" type="number" min="0" value={form.area_sqft} onChange={(e) => setForm({ ...form, area_sqft: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Starting Date</label>
                <input className="form-input" type="date" value={form.start_date} required onChange={(e) => setForm({ ...form, start_date: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Expected Completion Date</label>
                <input className="form-input" type="date" value={form.expected_completion_date} required onChange={(e) => setForm({ ...form, expected_completion_date: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Total Budget (INR)</label>
                <input className="form-input" type="number" min="0" value={form.total_budget} required onChange={(e) => setForm({ ...form, total_budget: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Spent Budget (INR)</label>
                <input className="form-input" type="number" min="0" value={form.spent_budget} onChange={(e) => setForm({ ...form, spent_budget: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Project Manager</label>
                <input className="form-input" value={form.manager_name} required onChange={(e) => setForm({ ...form, manager_name: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Status</label>
                <select className="form-select" value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
                  <option>Planned</option>
                  <option>Ongoing</option>
                  <option>Delayed</option>
                  <option>Completed</option>
                  <option>On Hold</option>
                </select>
              </div>
              <div className="form-group full">
                <label className="form-label">Overall Progress (%)</label>
                <input className="form-input" type="number" min="0" max="100" value={form.progress_pct} onChange={(e) => setForm({ ...form, progress_pct: e.target.value })} />
              </div>
              <div className="form-group full">
                <label className="form-label">Description</label>
                <textarea className="form-textarea" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
              </div>
              <div className="form-group full" style={{ flexDirection: 'row', justifyContent: 'flex-end', gap: 10, marginTop: 8 }}>
                <button type="button" className="btn btn-secondary" onClick={() => setModalOpen(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary" disabled={saving}>
                  {saving ? <span className="spinner" /> : null}
                  {editing ? 'Save Changes' : 'Create Project'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
