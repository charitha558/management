import React, { useCallback, useEffect, useState } from 'react';
import { AlertTriangle, Pencil, Plus, Trash2, X } from 'lucide-react';
import { api, formatINR } from '../services/api';
import StatusBadge from '../components/StatusBadge';

const CATEGORIES = ['Cement', 'Steel', 'Sand', 'Bricks', 'Gravel', 'Paint', 'Tiles'];

const EMPTY_MAT = {
  name: '',
  category: 'Cement',
  unit: 'Bags (50kg)',
  available_quantity: 100,
  used_quantity: 0,
  reorder_level: 50,
  unit_price: 380,
  supplier: '',
};

export default function MaterialsPage() {
  const [materials, setMaterials] = useState([]);
  const [transactions, setTransactions] = useState([]);
  const [categoryFilter, setCategoryFilter] = useState('All');
  const [lowOnly, setLowOnly] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(EMPTY_MAT);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    try {
      const [mats, txs] = await Promise.all([
        api.getMaterials({ category: categoryFilter, low_stock_only: lowOnly }),
        api.getMaterialTransactions(),
      ]);
      setMaterials(mats);
      setTransactions(txs);
      setError('');
    } catch (err) {
      setError(err.message);
    }
  }, [categoryFilter, lowOnly]);

  useEffect(() => {
    load();
  }, [load]);

  const lowCount = materials.filter((m) => m.is_low_stock).length;
  const totalValue = materials.reduce((s, m) => s + Number(m.inventory_value || 0), 0);
  const totalUsedValue = materials.reduce((s, m) => s + Number(m.used_quantity || 0) * Number(m.unit_price || 0), 0);

  const openAdd = () => {
    setEditing(null);
    setForm(EMPTY_MAT);
    setModalOpen(true);
  };

  const openEdit = (m) => {
    setEditing(m);
    setForm({
      name: m.name,
      category: m.category,
      unit: m.unit,
      available_quantity: m.available_quantity,
      used_quantity: m.used_quantity,
      reorder_level: m.reorder_level,
      unit_price: m.unit_price,
      supplier: m.supplier || '',
    });
    setModalOpen(true);
  };

  const handleSave = async (e) => {
    e.preventDefault();
    try {
      const payload = {
        ...form,
        available_quantity: Number(form.available_quantity),
        used_quantity: Number(form.used_quantity),
        reorder_level: Number(form.reorder_level),
        unit_price: Number(form.unit_price),
      };
      if (editing) {
        await api.updateMaterial(editing.id, payload);
      } else {
        await api.createMaterial(payload);
      }
      setModalOpen(false);
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (m) => {
    if (!window.confirm(`Delete material "${m.name}"?`)) return;
    try {
      await api.deleteMaterial(m.id);
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      {lowCount > 0 && (
        <div className="banner banner-warning">
          <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 1 }} />
          <span>
            <strong>Low-Stock Alert:</strong> {lowCount} material(s) are currently at or below their reorder level.
            Issue replenishment orders promptly to prevent site delays.
          </span>
        </div>
      )}

      {error && <div className="banner banner-danger">{error}</div>}

      <div className="grid-3" style={{ marginBottom: 20 }}>
        <div className="stat-card">
          <span className="stat-label">Stock On-Hand Value</span>
          <div className="stat-value">{formatINR(totalValue)}</div>
          <div className="stat-foot">Across {materials.length} inventory item(s)</div>
        </div>
        <div className="stat-card">
          <span className="stat-label">Estimated Used Expenses</span>
          <div className="stat-value">{formatINR(totalUsedValue)}</div>
          <div className="stat-foot">Cumulative consumed stock cost</div>
        </div>
        <div className="stat-card">
          <span className="stat-label">Low-Stock Items</span>
          <div className="stat-value" style={{ color: lowCount ? '#d97706' : '#059669' }}>{lowCount}</div>
          <div className="stat-foot">Below reorder threshold</div>
        </div>
      </div>

      <div className="toolbar">
        <div className="toolbar-group">
          <select className="form-select" style={{ width: 170 }} value={categoryFilter} onChange={(e) => setCategoryFilter(e.target.value)}>
            <option value="All">All Categories</option>
            {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
          </select>
          <label style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 13, cursor: 'pointer' }}>
            <input type="checkbox" checked={lowOnly} onChange={(e) => setLowOnly(e.target.checked)} />
            Low stock only
          </label>
        </div>
        <button className="btn btn-primary" onClick={openAdd}><Plus size={17} /> Add Material</button>
      </div>

      <div className="card" style={{ marginBottom: 20 }}>
        <div className="card-header"><h3 className="card-title">Construction Material Inventory</h3></div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Material</th>
                <th>Category</th>
                <th>Available</th>
                <th>Used</th>
                <th>Reorder Level</th>
                <th>Unit Price</th>
                <th>Value</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {materials.map((m) => (
                <tr key={m.id}>
                  <td>
                    <div style={{ fontWeight: 600 }}>{m.name}</div>
                    <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>{m.supplier || 'Standard Vendor'}</div>
                  </td>
                  <td><span className="badge badge-slate">{m.category}</span></td>
                  <td><strong>{m.available_quantity}</strong> {m.unit}</td>
                  <td>{m.used_quantity} {m.unit}</td>
                  <td>{m.reorder_level}</td>
                  <td>{formatINR(m.unit_price)}</td>
                  <td>{formatINR(m.inventory_value)}</td>
                  <td><StatusBadge status={m.is_low_stock ? 'Low Stock' : 'OK'} /></td>
                  <td>
                    <div style={{ display: 'flex', gap: 6 }}>
                      <button className="btn btn-secondary btn-sm" onClick={() => openEdit(m)}><Pencil size={14} /></button>
                      <button className="btn btn-danger btn-sm" onClick={() => handleDelete(m)}><Trash2 size={14} /></button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <div className="card-header"><h3 className="card-title">Recent Stock Transactions</h3></div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Material</th>
                <th>Type</th>
                <th>Quantity</th>
                <th>Total Cost</th>
                <th>Note</th>
              </tr>
            </thead>
            <tbody>
              {transactions.slice(0, 10).map((t) => (
                <tr key={t.id}>
                  <td style={{ fontWeight: 600 }}>{t.material_name}</td>
                  <td><span className={`badge ${t.transaction_type === 'IN' ? 'badge-green' : 'badge-amber'}`}>{t.transaction_type}</span></td>
                  <td>{t.quantity}</td>
                  <td>{formatINR(t.total_cost)}</td>
                  <td>{t.reference_note || '-'}</td>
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
              <h3 className="card-title">{editing ? 'Update Material Stock' : 'Add Construction Material'}</h3>
              <button className="btn btn-ghost btn-sm" onClick={() => setModalOpen(false)}><X size={18} /></button>
            </div>
            <form onSubmit={handleSave} className="form-grid">
              <div className="form-group">
                <label className="form-label">Material Name</label>
                <input className="form-input" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Category</label>
                <select className="form-select" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                  {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Unit</label>
                <input className="form-input" required placeholder="e.g., Bags (50kg), Tonnes" value={form.unit} onChange={(e) => setForm({ ...form, unit: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Supplier</label>
                <input className="form-input" value={form.supplier} onChange={(e) => setForm({ ...form, supplier: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Available Quantity</label>
                <input className="form-input" type="number" step="0.1" min="0" required value={form.available_quantity} onChange={(e) => setForm({ ...form, available_quantity: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Used Quantity</label>
                <input className="form-input" type="number" step="0.1" min="0" value={form.used_quantity} onChange={(e) => setForm({ ...form, used_quantity: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Reorder Alert Level</label>
                <input className="form-input" type="number" step="0.1" min="0" required value={form.reorder_level} onChange={(e) => setForm({ ...form, reorder_level: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Unit Price (INR)</label>
                <input className="form-input" type="number" step="0.01" min="0" required value={form.unit_price} onChange={(e) => setForm({ ...form, unit_price: e.target.value })} />
              </div>
              <div className="form-group full" style={{ flexDirection: 'row', justifyContent: 'flex-end', gap: 10 }}>
                <button type="button" className="btn btn-secondary" onClick={() => setModalOpen(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary">{editing ? 'Update Stock' : 'Add Material'}</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
