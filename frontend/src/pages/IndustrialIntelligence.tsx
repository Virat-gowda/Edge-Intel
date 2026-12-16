import React, { useEffect, useState } from 'react';
import { Factory, AlertTriangle, CheckCircle2, Clock, RefreshCw, Eye, Sliders } from 'lucide-react';

const API = '/api';

const VERDICT_COLOR: Record<string, string> = {
  PASS: 'text-emerald-400 border-emerald-500/40 bg-emerald-500/10',
  FAIL: 'text-rose-400 border-rose-500/40 bg-rose-500/10',
  REVIEW_REQUIRED: 'text-amber-400 border-amber-500/40 bg-amber-500/10',
  UNCERTAIN: 'text-slate-400 border-slate-500/40 bg-slate-500/10',
};

const DEFECT_COLORS: Record<string, string> = {
  crack: 'text-rose-400',
  scratch: 'text-amber-400',
  missing_component: 'text-red-500',
  deformation: 'text-orange-400',
  discoloration: 'text-yellow-400',
  contamination: 'text-purple-400',
};

export const IndustrialIntelligence: React.FC = () => {
  const [status, setStatus] = useState<any>(null);
  const [defects, setDefects] = useState<any>(null);
  const [inspections, setInspections] = useState<any[]>([]);
  const [config, setConfig] = useState({ enabled: true, enable_pose: true, enable_defect: true, defect_sensitivity: 0.6 });
  const [configOpen, setConfigOpen] = useState(false);

  const load = async () => {
    try {
      const [s, d, i] = await Promise.all([
        fetch(`${API}/industrial/status`).then(r => r.json()),
        fetch(`${API}/industrial/defects`).then(r => r.json()),
        fetch(`${API}/industrial/inspections?limit=20`).then(r => r.json()),
      ]);
      setStatus(s);
      setDefects(d);
      setInspections(i.inspections || []);
    } catch {}
  };

  useEffect(() => { load(); const t = setInterval(load, 5000); return () => clearInterval(t); }, []);

  const saveConfig = async () => {
    await fetch(`${API}/industrial/config`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
    setConfigOpen(false);
    load();
  };

  const eng = status?.industrial_engine || {};
  const hist = status?.object_history || {};

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Factory className="w-5 h-5 text-sky-400" /> Industrial Intelligence
          </h2>
          <p className="text-xs text-slate-400 mt-1">Defect detection, quality inspection, pose analysis and product history</p>
        </div>
        <div className="flex gap-2">
          <button onClick={() => setConfigOpen(v => !v)} className="p-2 rounded bg-edge-850 border border-edge-700 text-slate-400 hover:text-slate-200">
            <Sliders className="w-4 h-4" />
          </button>
          <button onClick={load} className="p-2 rounded bg-edge-850 border border-edge-700 text-slate-400 hover:text-slate-200">
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Config Panel */}
      {configOpen && (
        <div className="edge-panel p-5 space-y-4 border-sky-500/30">
          <h3 className="text-sm font-semibold text-sky-400">Industrial Engine Configuration</h3>
          <div className="grid grid-cols-2 gap-4 text-xs font-mono">
            {[
              { key: 'enabled', label: 'Engine Enabled' },
              { key: 'enable_pose', label: 'Pose Estimation' },
              { key: 'enable_defect', label: 'Defect Detection' },
            ].map(({ key, label }) => (
              <label key={key} className="flex items-center gap-2 cursor-pointer">
                <input type="checkbox" checked={(config as any)[key]}
                  onChange={e => setConfig(c => ({ ...c, [key]: e.target.checked }))}
                  className="rounded" />
                <span className="text-slate-300">{label}</span>
              </label>
            ))}
            <div>
              <label className="text-slate-400 block mb-1">Defect Sensitivity</label>
              <input type="range" min={0.1} max={1.0} step={0.05}
                value={config.defect_sensitivity}
                onChange={e => setConfig(c => ({ ...c, defect_sensitivity: parseFloat(e.target.value) }))}
                className="w-full" />
              <span className="text-sky-400">{(config.defect_sensitivity * 100).toFixed(0)}%</span>
            </div>
          </div>
          <button onClick={saveConfig} className="px-4 py-2 rounded bg-sky-500 text-edge-950 font-bold text-xs">Apply Config</button>
        </div>
      )}

      {/* Stat Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Total Inspected', value: eng.total_inspections ?? 0, icon: Eye, color: 'text-sky-400' },
          { label: 'Tracked Objects', value: hist.total_tracked ?? 0, icon: Factory, color: 'text-teal-400' },
          { label: 'Defective', value: hist.defective ?? 0, icon: AlertTriangle, color: 'text-rose-400' },
          { label: 'Nominal', value: hist.nominal ?? 0, icon: CheckCircle2, color: 'text-emerald-400' },
        ].map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="edge-panel p-4 text-center">
            <Icon className={`w-5 h-5 ${color} mx-auto mb-1`} />
            <div className={`text-2xl font-bold font-mono ${color}`}>{value}</div>
            <div className="text-[11px] text-slate-400 uppercase tracking-wide">{label}</div>
          </div>
        ))}
      </div>

      {/* Defect Summary */}
      {defects && (
        <div className="edge-panel p-5 space-y-3">
          <h3 className="text-sm font-semibold text-white flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-rose-400" /> Defect Type Distribution
          </h3>
          {Object.keys(defects.defect_type_counts || {}).length === 0 ? (
            <p className="text-xs text-slate-500 italic">No defects detected yet. Start Live Monitoring with Industrial profile.</p>
          ) : (
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
              {Object.entries(defects.defect_type_counts || {}).map(([type, count]) => (
                <div key={type} className="flex items-center justify-between p-3 rounded bg-edge-850 border border-edge-700">
                  <span className={`text-xs font-mono font-semibold ${DEFECT_COLORS[type] || 'text-slate-300'}`}>{type}</span>
                  <span className="text-sm font-bold text-white">{count as number}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Recent Inspections */}
      <div className="edge-panel p-5 space-y-3">
        <h3 className="text-sm font-semibold text-white flex items-center gap-2">
          <Clock className="w-4 h-4 text-sky-400" /> Recent Inspection Results
        </h3>
        {inspections.length === 0 ? (
          <p className="text-xs text-slate-500 italic">No inspections yet. Activate Industrial Inspection profile and start detection.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-xs font-mono">
              <thead>
                <tr className="text-slate-500 uppercase text-[10px] border-b border-edge-800">
                  <th className="text-left pb-2">Instance</th>
                  <th className="text-left pb-2">Class</th>
                  <th className="text-left pb-2">Verdict</th>
                  <th className="text-left pb-2">Quality</th>
                  <th className="text-left pb-2">Action</th>
                  <th className="text-left pb-2">Reason</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-edge-800">
                {inspections.map((ins, i) => {
                  const verdict = ins.inspection?.verdict || 'UNCERTAIN';
                  return (
                    <tr key={i} className="hover:bg-edge-850 transition-colors">
                      <td className="py-2 text-sky-400">{ins.instance_id}</td>
                      <td className="py-2 text-slate-300">{ins.object_class}</td>
                      <td className="py-2">
                        <span className={`px-1.5 py-0.5 rounded border text-[10px] ${VERDICT_COLOR[verdict] || VERDICT_COLOR.UNCERTAIN}`}>
                          {verdict}
                        </span>
                      </td>
                      <td className="py-2 text-slate-300">{((ins.inspection?.quality_score || 0) * 100).toFixed(0)}%</td>
                      <td className="py-2 text-slate-400">{ins.inspection?.action || 'N/A'}</td>
                      <td className="py-2 text-slate-500 max-w-xs truncate">{ins.inspection?.reason || ''}</td>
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
