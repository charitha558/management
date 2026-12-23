import React, { useEffect, useState } from 'react';
import {
  AlertTriangle,
  Bell,
  CheckCircle2,
  Clock,
  FolderKanban,
  IndianRupee,
  Info,
  TrendingUp,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api, formatINR } from '../services/api';
import StatusBadge from '../components/StatusBadge';

export default function DashboardPage({ onNavigate }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.dashboardSummary()
      .then((res) => setData(res))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="empty-state" style={{ paddingTop: 80 }}>
        <div className="spinner dark" style={{ width: 32, height: 32, margin: '0 auto 12px' }} />
        <div>Loading construction intelligence dashboard...</div>
      </div>
    );
  }

  if (error) {
    return <div className="banner banner-danger">Failed to load dashboard: {error}</div>;
  }

  const dk = data.demo_kpis;
  const lk = data.live_kpis;

  const kpiCards = [
    { label: 'Total Projects', value: dk.total_projects, sub: `${lk.total_projects} live in database`, icon: FolderKanban, bg: '#eff6ff', color: '#1d4ed8' },
    { label: 'Ongoing Projects', value: dk.ongoing_projects, sub: `${lk.ongoing_projects} live ongoing`, icon: Clock, bg: '#e0f2fe', color: '#0284c7' },
    { label: 'Completed Projects', value: dk.completed_projects, sub: `${lk.completed_projects} live completed`, icon: CheckCircle2, bg: '#ecfdf5', color: '#059669' },
    { label: 'Delayed Projects', value: dk.delayed_projects, sub: `${lk.delayed_projects} live delayed`, icon: AlertTriangle, bg: '#fef2f2', color: '#dc2626' },
    { label: 'Total Budget', value: dk.total_budget_label, sub: `Live: ${formatINR(lk.total_budget_inr)}`, icon: IndianRupee, bg: '#eef2ff', color: '#4338ca' },
    { label: 'Budget Utilization', value: `${dk.budget_utilization_pct}%`, sub: `Live: ${lk.budget_utilization_pct}% utilized`, icon: TrendingUp, bg: '#fffbeb', color: '#d97706' },
  ];

  return (
    <div>
      <div className="banner banner-info">
        <Info size={18} style={{ flexShrink: 0, marginTop: 1 }} />
        <div>
          <strong>Demo Data Notice:</strong> Headline KPI cards (24 projects, ₹5.5 Crore, 68% utilization)
          and the status donut reflect the requested <strong>B.Tech academic demo snapshot</strong>.
          Charts and tables below reflect live records stored in your connected database ({data.system_status.database_engine}).
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid-kpi">
        {kpiCards.map((c) => {
          const Icon = c.icon;
          return (
            <div className="stat-card" key={c.label}>
              <div className="stat-top">
                <span className="stat-label">{c.label}</span>
                <div className="stat-icon" style={{ background: c.bg, color: c.color }}>
                  <Icon size={20} />
                </div>
              </div>
              <div className="stat-value">{c.value}</div>
              <div className="stat-foot">
                <span className="badge badge-slate" style={{ fontSize: 10, padding: '2px 7px' }}>DEMO</span>
                <span>{c.sub}</span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Progress & Status Charts */}
      <div className="grid-2-1" style={{ marginBottom: 20 }}>
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Project Progress Comparison</h3>
              <p className="card-subtitle">Planned vs. actual completion percentage (live projects)</p>
            </div>
            <button className="btn btn-secondary btn-sm" onClick={() => onNavigate('progress')}>
              Manage Progress
            </button>
          </div>
          <div style={{ width: '100%', height: 280 }}>
            <ResponsiveContainer>
              <BarChart data={data.progress_chart} margin={{ top: 8, right: 16, left: -12, bottom: 12 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#475569' }} interval={0} angle={-12} textAnchor="end" height={48} />
                <YAxis unit="%" domain={[0, 100]} tick={{ fontSize: 11, fill: '#475569' }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="planned" name="Planned %" fill="#93c5fd" radius={[6, 6, 0, 0]} />
                <Bar dataKey="progress" name="Actual %" fill="#1d4ed8" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Project Status Distribution</h3>
              <p className="card-subtitle">Demo sample overview (Total: 24)</p>
            </div>
          </div>
          <div style={{ width: '100%', height: 280 }}>
            <ResponsiveContainer>
              <PieChart>
                <Pie
                  data={data.status_distribution}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={58}
                  outerRadius={92}
                  paddingAngle={4}
                  label={({ name, value }) => `${name}: ${value}`}
                >
                  {data.status_distribution.map((entry) => (
                    <Cell key={entry.name} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Budget Analytics & Notifications */}
      <div className="grid-2-1" style={{ marginBottom: 20 }}>
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Budget Analytics (INR Lakhs)</h3>
              <p className="card-subtitle">Total allocated budget vs. actual expenditure</p>
            </div>
            <button className="btn btn-secondary btn-sm" onClick={() => onNavigate('cost-estimation')}>
              Cost Estimator
            </button>
          </div>
          <div style={{ width: '100%', height: 260 }}>
            <ResponsiveContainer>
              <BarChart data={data.budget_chart} margin={{ top: 8, right: 16, left: -8, bottom: 12 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#475569' }} />
                <YAxis unit="L" tick={{ fontSize: 11, fill: '#475569' }} />
                <Tooltip formatter={(val) => `₹${val} Lakhs`} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="budgetLakhs" name="Total Budget" fill="#38bdf8" radius={[6, 6, 0, 0]} />
                <Bar dataKey="spentLakhs" name="Spent" fill="#0f2942" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="card-title"><Bell size={17} color="#1d4ed8" /> Notifications</h3>
          </div>
          <div style={{ display: 'grid', gap: 10 }}>
            {data.notifications.length === 0 ? (
              <div className="empty-state">No alerts right now.</div>
            ) : (
              data.notifications.map((n, idx) => (
                <div
                  key={idx}
                  className={`banner banner-${n.severity === 'danger' ? 'danger' : n.severity === 'warning' ? 'warning' : 'info'}`}
                  style={{ marginBottom: 0, padding: '10px 12px' }}
                >
                  <div>
                    <div style={{ fontWeight: 700, fontSize: 12.5 }}>{n.title}</div>
                    <div style={{ fontSize: 12, marginTop: 2 }}>{n.message}</div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Recent Projects & Activities */}
      <div className="grid-2-1">
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Recent Projects</h3>
              <p className="card-subtitle">Active projects tracked in the database</p>
            </div>
            <button className="btn btn-primary btn-sm" onClick={() => onNavigate('projects')}>
              View All Projects
            </button>
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Project</th>
                  <th>Location</th>
                  <th>Budget</th>
                  <th>Progress</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {data.recent_projects.map((p) => (
                  <tr key={p.id}>
                    <td>
                      <div style={{ fontWeight: 600 }}>{p.name}</div>
                      <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>{p.project_code} · {p.building_type}</div>
                    </td>
                    <td>{p.location}</td>
                    <td>{formatINR(p.total_budget)}</td>
                    <td style={{ minWidth: 110 }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11.5, marginBottom: 4 }}>
                        <span>{p.progress_pct}%</span>
                      </div>
                      <div className="progress-track">
                        <div className="progress-fill" style={{ width: `${p.progress_pct}%` }} />
                      </div>
                    </td>
                    <td><StatusBadge status={p.status} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Recent Activities</h3>
          </div>
          <div style={{ display: 'grid', gap: 12 }}>
            {data.recent_activities.map((a, idx) => (
              <div key={idx} style={{ borderBottom: idx < data.recent_activities.length - 1 ? '1px solid var(--border)' : 'none', paddingBottom: 10 }}>
                <div style={{ fontWeight: 600, fontSize: 13 }}>{a.title}</div>
                <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 2 }}>{a.subtitle}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
