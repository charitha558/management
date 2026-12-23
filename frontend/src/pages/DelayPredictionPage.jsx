import React, { useEffect, useState } from 'react';
import { ClockAlert, Info } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../services/api';
import StatusBadge from '../components/StatusBadge';

export default function DelayPredictionPage() {
  const [projects, setProjects] = useState([]);
  const [history, setHistory] = useState([]);
  const [form, setForm] = useState({
    project_id: '',
    planned_duration_days: 240,
    elapsed_days: 150,
    current_progress_pct: 48,
    labour_availability: 'Medium',
    material_availability: 'Low',
    weather_condition: 'Heavy Rain',
    project_complexity: 'High',
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.getProjects().then(setProjects).catch(() => {});
    api.getDelayPredictions().then(setHistory).catch(() => {});
  }, []);

  const handlePredict = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const payload = {
        ...form,
        project_id: form.project_id ? Number(form.project_id) : null,
        planned_duration_days: Number(form.planned_duration_days),
        elapsed_days: Number(form.elapsed_days),
        current_progress_pct: Number(form.current_progress_pct),
      };
      const res = await api.predictDelay(payload);
      setResult(res);
      api.getDelayPredictions().then(setHistory).catch(() => {});
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const breakdownChart = result
    ? Object.entries(result.score_breakdown || {}).map(([k, v]) => ({
        factor: k.replace('_', ' ').replace(/\b\w/g, (m) => m.toUpperCase()),
        points: v,
      }))
    : [];

  return (
    <div>
      <div className="banner banner-warning">
        <Info size={18} style={{ flexShrink: 0, marginTop: 1 }} />
        <span>
          <strong>Demo Prediction Notice:</strong> Because no validated historical construction delay dataset is attached,
          this module runs a <strong>transparent rule-based demo model</strong> normalized with Scikit-learn{' '}
          <code>MinMaxScaler</code>. Results are for academic demonstration only, <em>not</em> validated ML forecasts.
        </span>
      </div>

      {error && <div className="banner banner-danger">{error}</div>}

      <div className="grid-2" style={{ marginBottom: 20 }}>
        <div className="card">
          <div className="card-header">
            <h3 className="card-title"><ClockAlert size={18} color="#1d4ed8" /> Delay Risk Parameters</h3>
          </div>
          <form onSubmit={handlePredict} className="form-grid">
            <div className="form-group full">
              <label className="form-label">Project (Optional)</label>
              <select className="form-select" value={form.project_id} onChange={(e) => setForm({ ...form, project_id: e.target.value })}>
                <option value="">Standalone Assessment</option>
                {projects.map((p) => <option key={p.id} value={p.id}>{p.project_code} — {p.name}</option>)}
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Planned Duration (days)</label>
              <input className="form-input" type="number" min="1" required value={form.planned_duration_days} onChange={(e) => setForm({ ...form, planned_duration_days: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Elapsed Days</label>
              <input className="form-input" type="number" min="0" value={form.elapsed_days} onChange={(e) => setForm({ ...form, elapsed_days: e.target.value })} />
            </div>
            <div className="form-group full">
              <label className="form-label">Current Progress (%): {form.current_progress_pct}%</label>
              <input type="range" min="0" max="100" value={form.current_progress_pct} onChange={(e) => setForm({ ...form, current_progress_pct: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Labour Availability</label>
              <select className="form-select" value={form.labour_availability} onChange={(e) => setForm({ ...form, labour_availability: e.target.value })}>
                <option>High</option><option>Medium</option><option>Low</option><option>Critical</option>
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Material Availability</label>
              <select className="form-select" value={form.material_availability} onChange={(e) => setForm({ ...form, material_availability: e.target.value })}>
                <option>High</option><option>Medium</option><option>Low</option><option>Critical</option>
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Weather Condition</label>
              <select className="form-select" value={form.weather_condition} onChange={(e) => setForm({ ...form, weather_condition: e.target.value })}>
                <option>Clear</option><option>Normal</option><option>Cloudy</option>
                <option>Extreme Heat</option><option>Light Rain</option><option>Heavy Rain</option>
                <option>Monsoon</option><option>Storm</option>
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Project Complexity</label>
              <select className="form-select" value={form.project_complexity} onChange={(e) => setForm({ ...form, project_complexity: e.target.value })}>
                <option>Low</option><option>Medium</option><option>High</option><option>Very High</option>
              </select>
            </div>
            <div className="form-group full">
              <button type="submit" className="btn btn-primary btn-block" disabled={loading}>
                {loading ? <><span className="spinner" /> Evaluating Risk...</> : 'Run Delay Risk Assessment'}
              </button>
            </div>
          </form>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Prediction Output</h3>
            {result && <StatusBadge status={result.risk_level} />}
          </div>

          {!result ? (
            <div className="empty-state" style={{ paddingTop: 64 }}>
              Adjust project parameters and click <strong>Run Delay Risk Assessment</strong> to view risk level,
              potential delay drivers, and corrective actions.
            </div>
          ) : (
            <div style={{ display: 'grid', gap: 16 }}>
              <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap' }}>
                <div className="stat-card" style={{ flex: 1 }}>
                  <span className="stat-label">Risk Score</span>
                  <div className="stat-value">{result.risk_score} / 100</div>
                </div>
                <div className="stat-card" style={{ flex: 1 }}>
                  <span className="stat-label">Indicative Delay</span>
                  <div className="stat-value">~{result.estimated_delay_days} days</div>
                </div>
              </div>

              <div style={{ width: '100%', height: 190 }}>
                <ResponsiveContainer>
                  <BarChart data={breakdownChart}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="factor" tick={{ fontSize: 10.5 }} />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="points" name="Risk Points" fill="#1d4ed8" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div>
                <h4 style={{ margin: '0 0 6px', fontSize: 13.5 }}>Potential Delay Factors</h4>
                <ul style={{ margin: 0, paddingLeft: 18, fontSize: 13, lineHeight: 1.6 }}>
                  {result.potential_delay_factors.map((f, idx) => <li key={idx}>{f}</li>)}
                </ul>
              </div>

              <div>
                <h4 style={{ margin: '0 0 6px', fontSize: 13.5 }}>Suggested Corrective Actions</h4>
                <ul style={{ margin: 0, paddingLeft: 18, fontSize: 13, lineHeight: 1.6 }}>
                  {result.suggested_corrective_actions.map((a, idx) => <li key={idx}>{a}</li>)}
                </ul>
              </div>

              <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>{result.model_mode}</div>
            </div>
          )}
        </div>
      </div>

      {history.length > 0 && (
        <div className="card">
          <div className="card-header"><h3 className="card-title">Recent Delay Assessments</h3></div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Duration</th>
                  <th>Progress</th>
                  <th>Labour / Material</th>
                  <th>Weather</th>
                  <th>Risk Score</th>
                  <th>Risk Level</th>
                </tr>
              </thead>
              <tbody>
                {history.slice(0, 8).map((h) => (
                  <tr key={h.id}>
                    <td>{h.planned_duration_days} days</td>
                    <td>{h.current_progress_pct}%</td>
                    <td>{h.labour_availability} / {h.material_availability}</td>
                    <td>{h.weather_condition}</td>
                    <td><strong>{h.risk_score}</strong>/100</td>
                    <td><StatusBadge status={h.risk_level} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
