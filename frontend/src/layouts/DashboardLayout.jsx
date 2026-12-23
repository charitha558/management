import React, { useState } from 'react';
import {
  Activity,
  Bot,
  Calculator,
  Camera,
  ClockAlert,
  FileText,
  FileBarChart2,
  FolderKanban,
  HardHat,
  LayoutDashboard,
  LogOut,
  Menu,
  Package,
  Users,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const NAV_ITEMS = [
  { group: 'Overview', items: [
    { id: 'dashboard', label: 'Admin Dashboard', icon: LayoutDashboard },
  ]},
  { group: 'Management', items: [
    { id: 'projects', label: 'Projects', icon: FolderKanban },
    { id: 'progress', label: 'Progress Monitor', icon: Activity },
    { id: 'materials', label: 'Materials', icon: Package },
    { id: 'labour', label: 'Labour & Attendance', icon: Users },
  ]},
  { group: 'AI Intelligence', items: [
    { id: 'image-analysis', label: 'AI Image Analysis', icon: Camera },
    { id: 'cost-estimation', label: 'Cost Estimation', icon: Calculator },
    { id: 'delay-prediction', label: 'Delay Prediction', icon: ClockAlert },
    { id: 'documents', label: 'Document Intelligence', icon: FileText },
    { id: 'chatbot', label: 'AI Assistant', icon: Bot },
  ]},
  { group: 'Reporting', items: [
    { id: 'reports', label: 'PDF Reports', icon: FileBarChart2 },
  ]},
];

export default function DashboardLayout({ activePage, onNavigate, pageTitle, systemStatus, children }) {
  const { user, logout } = useAuth();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const initials = (user?.full_name || 'U')
    .split(' ')
    .map((p) => p[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();

  const handleSelect = (id) => {
    onNavigate(id);
    setSidebarOpen(false);
  };

  return (
    <div className="app-shell">
      <div
        className={`sidebar-overlay ${sidebarOpen ? 'open' : ''}`}
        onClick={() => setSidebarOpen(false)}
      />

      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
        <div className="sidebar-brand">
          <div className="brand-icon">
            <HardHat size={22} />
          </div>
          <div className="brand-text">
            <h1>ConstructAI</h1>
            <span>Intelligence Platform</span>
          </div>
          <button
            className="mobile-menu-btn"
            style={{ marginLeft: 'auto', background: 'transparent', borderColor: 'rgba(255,255,255,0.2)', color: '#fff' }}
            onClick={() => setSidebarOpen(false)}
            aria-label="Close sidebar"
          >
            <X size={18} />
          </button>
        </div>

        <nav className="sidebar-nav">
          {NAV_ITEMS.map((section) => (
            <div key={section.group}>
              <div className="nav-section-label">{section.group}</div>
              {section.items.map((item) => {
                const Icon = item.icon;
                return (
                  <button
                    key={item.id}
                    className={`nav-item ${activePage === item.id ? 'active' : ''}`}
                    onClick={() => handleSelect(item.id)}
                  >
                    <Icon size={18} />
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </div>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div className="user-card">
            <div className="user-avatar">{initials}</div>
            <div className="user-meta">
              <div className="name">{user?.full_name || 'Demo User'}</div>
              <div className="role">{(user?.role || 'admin').replace('_', ' ')}</div>
            </div>
          </div>
          <button className="btn btn-secondary btn-sm btn-block" onClick={logout}>
            <LogOut size={15} />
            Sign Out
          </button>
        </div>
      </aside>

      <div className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu-btn"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open menu"
            >
              <Menu size={20} />
            </button>
            <h2 className="topbar-title">{pageTitle}</h2>
          </div>

          <div className="topbar-right">
            {systemStatus?.database_engine && (
              <span className="badge badge-slate">DB: {systemStatus.database_engine}</span>
            )}
            <span className={`badge ${systemStatus?.gemini_configured ? 'badge-green' : 'badge-amber'}`}>
              {systemStatus?.gemini_configured ? 'Gemini Live' : 'AI Demo Mode'}
            </span>
          </div>
        </header>

        <main className="page-content">{children}</main>
      </div>
    </div>
  );
}
