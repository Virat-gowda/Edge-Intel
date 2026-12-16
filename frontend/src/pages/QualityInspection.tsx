import React, { useEffect, useState } from 'react';
import { ClipboardCheck, CheckCircle2, XCircle, AlertTriangle, Eye, RefreshCw, Filter } from 'lucide-react';

const API = '/api';

const VERDICT_STYLE: Record<string, string> = {
  PASS: 'bg-emerald-500/10 border-emerald-500/40 text-emerald-400',
  FAIL: 'bg-rose-500/10 border-rose-500/40 text-rose-400',
  REVIEW_REQUIRED: 'bg-amber-500/10 border-amber-500/40 text-amber-400',
  UNCERTAIN: 'bg-slate-500/10 border-slate-500/40 text-slate-400',
};

export const QualityInspection: React.FC = () => {
  const [defects, setDefects] = useState<any>(null);
  const [inspections, setInspections] = useState<any[]>([]);
  const [filter, setFilter] = useState('ALL');

  const load = async () => {
    try {
      const [d, i] = await Promise.all([
        fetch(`${API}/industrial/defects`).then(r => r.json()),
        fetch(`${API}/industrial/inspections?limit=50`).then(r => r.json()),
      ]);
      setDefects(d);
      setInspections(i.inspections || []);
    } catch {}
  };

  useEffect(() => { load(); const t = setInterval(load, 5000); return () => clearInterval(t); }, []);

  const filtered = filter === 'ALL' ? inspections : inspections.filter(i => i.inspection?.verdict === filter);

  const passCount = inspections.filter(i => i.inspection?.verdict === 'PASS').length;
  const failCount = inspections.filter(i => i.inspection?.verdict === 'FAIL').length;
  const reviewCount = inspections.filter(i => i.inspection?.verdict === 'REVIEW_REQUIRED').length;
  const passRate = inspections.length > 0 ? ((passCount / inspections.length) * 100).toFixed(1) : 'N/A';

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <ClipboardCheck className="w-5 h-5 text-sky-400" /> Quality Inspection
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Inspection queue, pass/fail verdicts, defect classifications and human review flags
          </p>
        </div>
        <button onClick={load} className="p-2 rounded bg-edge-850 border border-edge-700 text-slate-400 hover:text-slate-200">
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      {/* KPIs */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Pass Rate', value: `${passRate}%`, color: 'text-emerald-400', icon: CheckCircle2 },
          { label: 'PASS', value: passCount, color: 'text-emerald-400', icon: CheckCircle2 },
          { label: 'FAIL', value: failCount, color: 'text-rose-400', icon: XCircle },
          { label: 'Review Needed', value: reviewCount, color: 'text-amber-400', icon: AlertTriangle },
        ].map(({ label, value, color, icon: Icon }) => (
          <div key={label} className="edge-panel p-4 text-center">
            <Icon className={`w-5 h-5 ${color} mx-auto mb-1`} />
            <div className={`text-2xl font-bold font-mono ${color}`}>{value}</div>
            <div className="text-[11px] text-slate-400 uppercase">{label}</div>
          </div>
        ))}
      </div>

      {/* Defect breakdown */}
      {defects && Object.keys(defects.defect_type_counts || {}).length > 0 && (
        <div className="edge-panel p-5 space-y-3">
          <h3 className="text-sm font-semibold text-white">Defect Breakdown</h3>
          <div className="space-y-2">
            {Object.entries(defects.defect_type_counts || {}).map(([type, count]) => {
              const max = Math.max(...Object.values(defects.defect_type_counts || {}).map(Number));
              const pct = max > 0 ? (Number(count) / max) * 100 : 0;
              return (
                <div key={type} className="flex items-center gap-3 text-xs font-mono">
                  <span className="w-28 text-slate-400 capitalize">{type.replace('_', ' ')}</span>
                  <div className="flex-1 bg-edge-800 rounded-full h-2">
                    <div className="h-2 rounded-full bg-rose-500/70" style={{ width: `${pct}%` }} />
                  </div>
                  <span className="w-6 text-right text-rose-400">{count as number}</span>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Inspection Queue */}
      <div className="edge-panel p-5 space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-white flex items-center gap-2">
            <Eye className="w-4 h-4 text-sky-400" /> Inspection Log
          </h3>
          <div className="flex gap-1">
            {['ALL', 'PASS', 'FAIL', 'REVIEW_REQUIRED'].map(v => (
              <button key={v} onClick={() => setFilter(v)}
                className={`text-[10px] px-2 py-1 rounded font-mono border transition-colors ${filter === v ? 'bg-sky-500/20 border-sky-500/40 text-sky-300' : 'border-edge-700 text-slate-500 hover:text-slate-300'}`}>
                {v === 'ALL' ? 'All' : v === 'REVIEW_REQUIRED' ? 'Review' : v}
              </button>
            ))}
          </div>
        </div>

        {filtered.length === 0 ? (
          <p className="text-xs text-slate-500 italic">
            No inspections matching filter. Activate Industrial Inspection profile and start detection.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-xs font-mono">
              <thead>
                <tr className="text-slate-500 uppercase text-[10px] border-b border-edge-800">
                  <th className="text-left pb-2">Time</th>
                  <th className="text-left pb-2">Instance</th>
                  <th className="text-left pb-2">Class</th>
                  <th className="text-left pb-2">Verdict</th>
                  <th className="text-left pb-2">Quality</th>
                  <th className="text-left pb-2">Action</th>
                  <th className="text-left pb-2">Defects</th>
                  <th className="text-left pb-2">Review?</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-edge-800">
                {filtered.map((ins, i) => {
                  const verdict = ins.inspection?.verdict || 'UNCERTAIN';
                  const needsReview = ins.inspection?.requires_human_review;
                  return (
                    <tr key={i} className={`hover:bg-edge-850 ${needsReview ? 'bg-amber-500/5' : ''}`}>
                      <td className="py-2 text-slate-500">{ins.timestamp?.slice(11, 19)}</td>
                      <td className="py-2 text-sky-400">{ins.instance_id}</td>
                      <td className="py-2 text-slate-300">{ins.object_class}</td>
                      <td className="py-2">
                        <span className={`text-[10px] px-1.5 py-0.5 rounded border ${VERDICT_STYLE[verdict] || VERDICT_STYLE.UNCERTAIN}`}>{verdict}</span>
                      </td>
                      <td className="py-2 text-slate-300">{((ins.inspection?.quality_score || 0) * 100).toFixed(0)}%</td>
                      <td className="py-2 text-slate-400">{ins.inspection?.action || 'N/A'}</td>
                      <td className="py-2 text-rose-400">
                        {(ins.defects || []).map((d: any) => d.type).join(', ') || '—'}
                      </td>
                      <td className="py-2">
                        {needsReview ? <AlertTriangle className="w-3.5 h-3.5 text-amber-400" /> : <CheckCircle2 className="w-3.5 h-3.5 text-slate-600" />}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
