import React, { useState } from 'react';
import {
  AlertCircle,
  ArrowRight,
  Bot,
  Calculator,
  Camera,
  CheckCircle2,
  HardHat,
  ShieldCheck,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function AuthPage() {
  const { login, register, loading } = useAuth();
  const [mode, setMode] = useState('login');
  const [error, setError] = useState('');
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    role: 'project_manager',
    phone: '',
    department: 'Civil Engineering',
  });

  const handleChange = (e) => {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      if (mode === 'login') {
        if (!form.email || !form.password) {
          setError('Please enter both email and password.');
          return;
        }
        await login(form.email, form.password);
      } else {
        if (!form.full_name || !form.email || form.password.length < 6) {
          setError('Please fill name, valid email, and password (min 6 characters).');
          return;
        }
        await register(form);
      }
    } catch (err) {
      setError(err.message || 'Authentication failed.');
    }
  };

  const fillDemo = (role) => {
    setMode('login');
    setError('');
    setForm((prev) => ({
      ...prev,
      email: role === 'admin' ? 'admin@constructai.demo' : 'manager@constructai.demo',
      password: role === 'admin' ? 'Admin@123' : 'Manager@123',
    }));
  };

  return (
    <div className="auth-wrapper">
      <div className="auth-hero">
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 42 }}>
            <div className="brand-icon" style={{ width: 46, height: 46 }}>
              <HardHat size={26} />
            </div>
            <div>
              <div style={{ fontSize: 20, fontWeight: 800, letterSpacing: '-0.02em' }}>ConstructAI</div>
              <div style={{ fontSize: 12, color: '#93c5fd' }}>B.Tech Academic Intelligence Suite</div>
            </div>
          </div>

          <h1 style={{ fontSize: 38, lineHeight: 1.15, margin: '0 0 18px', fontWeight: 800, letterSpacing: '-0.03em' }}>
            AI-Powered Construction<br />Management &amp; Intelligence
          </h1>
          <p style={{ color: '#cbd5e1', fontSize: 15.5, lineHeight: 1.65, maxWidth: 480, margin: '0 0 32px' }}>
            Monitor projects, estimate real construction costs, assess delay risks, inspect site images,
            analyze PDF contracts, manage inventory and workforce, and generate executive PDF reports.
          </p>

          <div style={{ display: 'grid', gap: 14, maxWidth: 460 }}>
            {[
              { icon: Camera, text: 'OpenCV, YOLO & Gemini Vision site image diagnostics' },
              { icon: Calculator, text: 'Deterministic INR cost estimation with Recharts analytics' },
              { icon: Bot, text: 'Database-grounded Construction AI Assistant chatbot' },
              { icon: ShieldCheck, text: 'Role-based access for Admin & Project Managers' },
            ].map((item, idx) => {
              const Icon = item.icon;
              return (
                <div key={idx} style={{ display: 'flex', alignItems: 'center', gap: 12, color: '#e2e8f0', fontSize: 14 }}>
                  <div style={{ width: 34, height: 34, borderRadius: 9, background: 'rgba(255,255,255,0.12)', display: 'grid', placeItems: 'center' }}>
                    <Icon size={17} color="#7dd3fc" />
                  </div>
                  <span>{item.text}</span>
                </div>
              );
            })}
          </div>
        </div>

        <div style={{ fontSize: 12.5, color: '#93c5fd', display: 'flex', alignItems: 'center', gap: 8 }}>
          <CheckCircle2 size={15} />
          <span>Built with React, Vite, FastAPI, SQLAlchemy, Scikit-learn, PyMuPDF &amp; ReportLab</span>
        </div>
      </div>

      <div className="auth-form-side">
        <div className="auth-card">
          <div style={{ display: 'flex', gap: 6, background: '#f1f5f9', padding: 4, borderRadius: 11, marginBottom: 24 }}>
            <button
              type="button"
              className={`btn btn-sm ${mode === 'login' ? 'btn-primary' : 'btn-ghost'}`}
              style={{ flex: 1 }}
              onClick={() => { setMode('login'); setError(''); }}
            >
              Sign In
            </button>
            <button
              type="button"
              className={`btn btn-sm ${mode === 'register' ? 'btn-primary' : 'btn-ghost'}`}
              style={{ flex: 1 }}
              onClick={() => { setMode('register'); setError(''); }}
            >
              Create Account
            </button>
          </div>

          <h2 style={{ margin: '0 0 6px', fontSize: 22, fontWeight: 800 }}>
            {mode === 'login' ? 'Welcome back' : 'Register an account'}
          </h2>
          <p style={{ margin: '0 0 20px', fontSize: 13.5, color: 'var(--text-muted)' }}>
            {mode === 'login'
              ? 'Sign in to access your construction intelligence dashboard.'
              : 'Choose Admin or Project Manager role to get started.'}
          </p>

          {error && (
            <div className="banner banner-danger" style={{ marginBottom: 16 }}>
              <AlertCircle size={17} style={{ flexShrink: 0, marginTop: 1 }} />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} style={{ display: 'grid', gap: 14 }}>
            {mode === 'register' && (
              <div className="form-group">
                <label className="form-label">Full Name</label>
                <input
                  className="form-input"
                  name="full_name"
                  placeholder="e.g., Arjun Mehta"
                  value={form.full_name}
                  onChange={handleChange}
                  required
                />
              </div>
            )}

            <div className="form-group">
              <label className="form-label">Email Address</label>
              <input
                className="form-input"
                type="email"
                name="email"
                placeholder="name@company.com"
                value={form.email}
                onChange={handleChange}
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label">Password</label>
              <input
                className="form-input"
                type="password"
                name="password"
                placeholder={mode === 'login' ? 'Enter password' : 'Minimum 6 characters'}
                value={form.password}
                onChange={handleChange}
                required
              />
            </div>

            {mode === 'register' && (
              <div className="form-grid">
                <div className="form-group">
                  <label className="form-label">Role</label>
                  <select className="form-select" name="role" value={form.role} onChange={handleChange}>
                    <option value="project_manager">Project Manager</option>
                    <option value="admin">Admin</option>
                  </select>
                </div>
                <div className="form-group">
                  <label className="form-label">Department</label>
                  <input
                    className="form-input"
                    name="department"
                    value={form.department}
                    onChange={handleChange}
                  />
                </div>
              </div>
            )}

            <button className="btn btn-primary btn-block" type="submit" disabled={loading} style={{ marginTop: 6, padding: '11px 16px' }}>
              {loading ? <span className="spinner" /> : <ArrowRight size={17} />}
              {mode === 'login' ? 'Sign In to Dashboard' : 'Create Account'}
            </button>
          </form>

          <div style={{ marginTop: 22, paddingTop: 18, borderTop: '1px solid var(--border)' }}>
            <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-muted)', marginBottom: 10 }}>
              Quick Demo Credentials (Seeded Accounts)
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <button type="button" className="btn btn-secondary btn-sm" style={{ flex: 1 }} onClick={() => fillDemo('admin')}>
                Fill Admin Demo
              </button>
              <button type="button" className="btn btn-secondary btn-sm" style={{ flex: 1 }} onClick={() => fillDemo('manager')}>
                Fill Manager Demo
              </button>
            </div>
            <div style={{ fontSize: 11.5, color: 'var(--text-muted)', marginTop: 8, lineHeight: 1.5 }}>
              Admin: <code>admin@constructai.demo</code> / <code>Admin@123</code><br />
              Manager: <code>manager@constructai.demo</code> / <code>Manager@123</code>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
