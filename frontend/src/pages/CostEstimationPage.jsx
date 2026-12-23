import React, { useEffect, useState } from 'react';
import { Calculator } from 'lucide-react';
import {
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
} from 'recharts';
import { api, formatINR } from '../services/api';

const PIE_COLORS = ['#1d4ed8', '#0ea5e9', '#10b981', '#f59e0b', '#6366f1'];

export default function CostEstimationPage() {
  const [projects, setProjects] = useState([]);
  const [form, setForm] = useState({
    project_id: '',
    building_area_sqft: 2400,
    floors: 2,
    construction_type: 'Residential',
    cement_qty: 960,
    cement_rate: 385,
    steel_qty: 9.5,
    steel_rate: 64500,
    sand_qty: 3200,
    sand_rate: 58,
    labour_cost: 720000,
    other_expenses_pct: 12,
  });
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.getProjects().then(setProjects).catch(() => {});
  }, []);

  const handleCalculate = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const payload = {
        ...form,
        project_id: form.project_id ? Number(form.project_id) : null,
        building_area_sqft: Number(form.building_area_sqft),
        floors: Number(form.floors),
        cement_qty: Number(form.cement_qty),
        cement_rate: Number(form.cement_rate),
        steel_qty: Number(form.steel_qty),
        steel_rate: Number(form.steel_rate),
        sand_qty: Number(form.sand_qty),
        sand_rate: Number(form.sand_rate),
        labour_cost: Number(form.labour_cost),
        other_expenses_pct: Number(form.other_expenses_pct),
      };
      const res = await api.estimateCost(payload);
      setResult(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      {error && <div className="banner banner-danger">{error}</div>}

      <div className="grid-2">
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title"><Calculator size={18} color="#1d4ed8" /> Construction Cost Estimator</h3>
              <p className="card-subtitle">Exact deterministic calculations strictly from your entered values</p>
            </div>
          </div>

          <form onSubmit={handleCalculate} className="form-grid">
            <div className="form-group full">
              <label className="form-label">Link to Project (Optional)</label>
              <select className="form-select" value={form.project_id} onChange={(e) => setForm({ ...form, project_id: e.target.value })}>
                <option value="">Standalone Estimate</option>
                {projects.map((p) => <option key={p.id} value={p.id}>{p.project_code} — {p.name}</option>)}
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Building Area (sq.ft / floor)</label>
              <input className="form-input" type="number" min="1" required value={form.building_area_sqft} onChange={(e) => setForm({ ...form, building_area_sqft: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Number of Floors</label>
              <input className="form-input" type="number" min="1" required value={form.floors} onChange={(e) => setForm({ ...form, floors: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Construction Type</label>
              <select className="form-select" value={form.construction_type} onChange={(e) => setForm({ ...form, construction_type: e.target.value })}>
                <option>Residential</option><option>Commercial</option><option>Industrial</option>
                <option>Institutional</option><option>Infrastructure</option>
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Other Expenses Allowance (%)</label>
              <input className="form-input" type="number" min="0" max="100" step="0.5" value={form.other_expenses_pct} onChange={(e) => setForm({ ...form, other_expenses_pct: e.target.value })} />
            </div>

            <div className="form-group">
              <label className="form-label">Cement Qty (Bags)</label>
              <input className="form-input" type="number" min="0" step="1" required value={form.cement_qty} onChange={(e) => setForm({ ...form, cement_qty: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Cement Rate (₹/Bag)</label>
              <input className="form-input" type="number" min="0" step="1" required value={form.cement_rate} onChange={(e) => setForm({ ...form, cement_rate: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Steel Qty (Tonnes)</label>
              <input className="form-input" type="number" min="0" step="0.1" required value={form.steel_qty} onChange={(e) => setForm({ ...form, steel_qty: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Steel Rate (₹/Tonne)</label>
              <input className="form-input" type="number" min="0" step="100" required value={form.steel_rate} onChange={(e) => setForm({ ...form, steel_rate: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Sand Qty (cu.ft)</label>
              <input className="form-input" type="number" min="0" step="10" required value={form.sand_qty} onChange={(e) => setForm({ ...form, sand_qty: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Sand Rate (₹/cu.ft)</label>
              <input className="form-input" type="number" min="0" step="1" required value={form.sand_rate} onChange={(e) => setForm({ ...form, sand_rate: e.target.value })} />
            </div>
            <div className="form-group full">
              <label className="form-label">Estimated Labour Cost (INR)</label>
              <input className="form-input" type="number" min="0" step="1000" required value={form.labour_cost} onChange={(e) => setForm({ ...form, labour_cost: e.target.value })} />
            </div>
            <div className="form-group full">
              <button type="submit" className="btn btn-primary btn-block" disabled={loading}>
                {loading ? <><span className="spinner" /> Calculating...</> : 'Calculate & Save Estimate'}
              </button>
            </div>
          </form>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Cost Breakdown &amp; Distribution</h3>
          </div>
          {!result ? (
            <div className="empty-state" style={{ paddingTop: 72 }}>
              Enter your material quantities, rates, and labour cost on the left to calculate an exact INR estimate.
            </div>
          ) : (
            <div>
              <div style={{ background: 'linear-gradient(135deg, #0b1e36, #1d4ed8)', color: '#fff', padding: 20, borderRadius: 14, marginBottom: 18 }}>
                <div style={{ fontSize: 12, opacity: 0.85 }}>Total Estimated Budget</div>
                <div style={{ fontSize: 30, fontWeight: 800, marginTop: 4 }}>{formatINR(result.total_estimated_cost)}</div>
                <div style={{ fontSize: 12, opacity: 0.88, marginTop: 6 }}>
                  {formatINR(result.cost_per_sqft_builtup)} / sq.ft (built-up: {result.total_builtup_sqft.toLocaleString('en-IN')} sq.ft)
                </div>
              </div>

              <div className="table-wrap" style={{ marginBottom: 14 }}>
                <table className="data-table">
                  <tbody>
                    <tr><td>Cement Cost</td><td style={{ textAlign: 'right', fontWeight: 600 }}>{formatINR(result.cement_cost)}</td></tr>
                    <tr><td>Steel Cost</td><td style={{ textAlign: 'right', fontWeight: 600 }}>{formatINR(result.steel_cost)}</td></tr>
                    <tr><td>Sand Cost</td><td style={{ textAlign: 'right', fontWeight: 600 }}>{formatINR(result.sand_cost)}</td></tr>
                    <tr><td>Labour Cost</td><td style={{ textAlign: 'right', fontWeight: 600 }}>{formatINR(result.labour_cost)}</td></tr>
                    <tr><td>Other Expenses ({result.other_expenses_pct}%)</td><td style={{ textAlign: 'right', fontWeight: 600 }}>{formatINR(result.other_expenses)}</td></tr>
                  </tbody>
                </table>
              </div>

              <div style={{ width: '100%', height: 250 }}>
                <ResponsiveContainer>
                  <PieChart>
                    <Pie data={result.distribution} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={52} outerRadius={86} paddingAngle={3}>
                      {result.distribution.map((item, idx) => (
                        <Cell key={item.name} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(val) => formatINR(val)} />
                    <Legend wrapperStyle={{ fontSize: 12 }} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 6 }}>{result.calculation_note}</div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
