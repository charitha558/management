import React from 'react';

export default function StatusBadge({ status }) {
  const s = String(status || '').toLowerCase();
  let cls = 'badge-slate';

  if (['completed', 'low', 'present', 'available', 'ok', 'healthy', 'assigned'].includes(s)) {
    cls = 'badge-green';
  } else if (['ongoing', 'planned', 'info'].includes(s)) {
    cls = 'badge-blue';
  } else if (['medium', 'half-day', 'on hold', 'on leave', 'warning', 'low stock'].includes(s)) {
    cls = 'badge-amber';
  } else if (['delayed', 'high', 'absent', 'critical', 'danger', 'inactive'].includes(s)) {
    cls = 'badge-red';
  }

  return <span className={`badge ${cls}`}>{status}</span>;
}
