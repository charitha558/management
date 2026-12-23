import React, { useEffect, useState } from 'react';
import { Camera, Info, ShieldAlert, UploadCloud } from 'lucide-react';
import { api } from '../services/api';

export default function ImageAnalysisPage() {
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [notes, setNotes] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);

  useEffect(() => {
    api.getImageAnalyses().then(setHistory).catch(() => {});
  }, []);

  const handleFile = (e) => {
    const picked = e.target.files?.[0];
    if (!picked) return;
    setFile(picked);
    setPreviewUrl(URL.createObjectURL(picked));
    setResult(null);
    setError('');
  };

  const handleAnalyze = async () => {
    if (!file) {
      setError('Please select a construction site image first.');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const fd = new FormData();
      fd.append('file', file);
      fd.append('notes', notes);
      const res = await api.analyzeImage(fd);
      setResult(res);
      api.getImageAnalyses().then(setHistory).catch(() => {});
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="banner banner-info">
        <Info size={18} style={{ flexShrink: 0, marginTop: 1 }} />
        <span>
          <strong>Integrity Guarantee:</strong> This analyzer uses genuine OpenCV image diagnostics, optional local
          YOLO weights (if configured), and Google Gemini multimodal vision (when <code>GEMINI_API_KEY</code> is set).
          It never fabricates detected objects or safety concerns.
        </span>
      </div>

      {error && <div className="banner banner-danger">{error}</div>}

      <div className="grid-2" style={{ marginBottom: 20 }}>
        <div className="card">
          <div className="card-header">
            <h3 className="card-title"><Camera size={18} color="#1d4ed8" /> Upload Construction Site Image</h3>
          </div>

          <label className="dropzone" style={{ display: 'block', marginBottom: 14 }}>
            <input type="file" accept="image/*" onChange={handleFile} style={{ display: 'none' }} />
            <UploadCloud size={32} color="#2563eb" style={{ marginBottom: 8 }} />
            <div style={{ fontWeight: 600, fontSize: 14 }}>
              {file ? file.name : 'Click to upload JPG, PNG, or WEBP site photo'}
            </div>
            <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 4 }}>
              Image is processed on the backend server via OpenCV / YOLO / Gemini Vision
            </div>
          </label>

          {previewUrl && (
            <div className="image-preview-box" style={{ marginBottom: 14 }}>
              <img src={previewUrl} alt="Site preview" />
            </div>
          )}

          <div className="form-group" style={{ marginBottom: 14 }}>
            <label className="form-label">Optional Context Note</label>
            <input
              className="form-input"
              placeholder="e.g., Floor 5 column formwork inspection"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
            />
          </div>

          <button className="btn btn-primary btn-block" onClick={handleAnalyze} disabled={loading || !file}>
            {loading ? <><span className="spinner" /> Analyzing Image...</> : 'Analyze Construction Image'}
          </button>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Analysis Results</h3>
            {result && (
              <span className={`badge ${result.ai_powered ? 'badge-green' : 'badge-amber'}`}>
                {result.analysis_mode}
              </span>
            )}
          </div>

          {!result ? (
            <div className="empty-state" style={{ paddingTop: 64 }}>
              Upload a site photo and click <strong>Analyze Construction Image</strong> to inspect objective
              image quality metrics, visible objects, activities, and safety observations.
            </div>
          ) : (
            <div style={{ display: 'grid', gap: 16 }}>
              <div>
                <h4 style={{ margin: '0 0 6px', fontSize: 13.5 }}>Summary</h4>
                <p style={{ margin: 0, fontSize: 13.5, lineHeight: 1.55, color: 'var(--text-secondary)' }}>
                  {result.summary}
                </p>
              </div>

              <div>
                <h4 style={{ margin: '0 0 6px', fontSize: 13.5 }}>Detected Objects</h4>
                {result.detected_objects?.length ? (
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                    {result.detected_objects.map((o, idx) => (
                      <span key={idx} className="badge badge-blue">
                        {o.label} {o.confidence ? `(${o.confidence})` : ''}
                      </span>
                    ))}
                  </div>
                ) : (
                  <div style={{ fontSize: 12.5, color: 'var(--text-muted)' }}>
                    No semantic objects claimed (enable Gemini Vision API key or YOLO weights for object detection).
                  </div>
                )}
              </div>

              <div>
                <h4 style={{ margin: '0 0 6px', fontSize: 13.5 }}>Observations</h4>
                <ul style={{ margin: 0, paddingLeft: 18, fontSize: 13, lineHeight: 1.6 }}>
                  {(result.observations || []).map((o, idx) => <li key={idx}>{o}</li>)}
                </ul>
              </div>

              {result.safety_concerns?.length > 0 && (
                <div className="banner banner-warning" style={{ marginBottom: 0 }}>
                  <ShieldAlert size={18} style={{ flexShrink: 0, marginTop: 1 }} />
                  <div>
                    <strong>Potential Visible Safety Concerns:</strong>
                    <ul style={{ margin: '4px 0 0', paddingLeft: 18 }}>
                      {result.safety_concerns.map((s, idx) => <li key={idx}>{s}</li>)}
                    </ul>
                  </div>
                </div>
              )}

              <div>
                <h4 style={{ margin: '0 0 6px', fontSize: 13.5 }}>Recommendations</h4>
                <ul style={{ margin: 0, paddingLeft: 18, fontSize: 13, lineHeight: 1.6 }}>
                  {(result.recommendations || []).map((r, idx) => <li key={idx}>{r}</li>)}
                </ul>
              </div>
            </div>
          )}
        </div>
      </div>

      {history.length > 0 && (
        <div className="card">
          <div className="card-header"><h3 className="card-title">Recent Image Analyses</h3></div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>File</th>
                  <th>Processing Engine</th>
                  <th>Objects Found</th>
                  <th>Quality</th>
                </tr>
              </thead>
              <tbody>
                {history.map((h) => (
                  <tr key={h.id}>
                    <td style={{ fontWeight: 600 }}>{h.filename}</td>
                    <td><span className="badge badge-slate">{h.analysis_mode}</span></td>
                    <td>{h.detected_objects?.length || 0}</td>
                    <td>{h.image_metrics?.visual_quality || '-'}</td>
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
