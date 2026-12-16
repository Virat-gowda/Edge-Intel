import React, { useEffect, useState } from 'react';
import { History, Eye, AlertTriangle, CheckCircle2, RefreshCw, Search, ChevronRight } from 'lucide-react';

const API = '/api';

const CONDITION_STYLE: Record<string, string> = {
  nominal: 'text-emerald-400 border-emerald-500/30 bg-emerald-500/5',
  defective: 'text-rose-400 border-rose-500/30 bg-rose-500/5',
  marginal: 'text-amber-400 border-amber-500/30 bg-amber-500/5',
  unknown: 'text-slate-400 border-slate-500/30 bg-slate-500/5',
};

export const ObjectHistory: React.FC = () => {
  const [stats, setStats] = useState<any>(null);
  const [instances, setInstances] = useState<any[]>([]);
  const [selected, setSelected] = useState<any>(null);
  const [filter, setFilter] = useState({ condition: '', object_class: '' });
  const [humanVerify, setHumanVerify] = useState<{ show: boolean; instanceId: string }>({ show: false, instanceId: '' });
  const [verdict, setVerdict] = useState('correct');
  const [notes, setNotes] = useState('');

  const load = async () => {
    try {
      const params = new URLSearchParams();
      if (filter.condition) params.set('condition', filter.condition);
      if (filter.object_class) params.set('object_class', filter.object_class);
      const [s, inst] = await Promise.all([
        fetch(`${API}/history/stats`).then(r => r.json()),
        fetch(`${API}/history/instances?${params}&limit=100`).then(r => r.json()),
      ]);
      setStats(s);
      setInstances(inst.instances || []);
    } catch {}
  };

  useEffect(() => { load(); const t = setInterval(load, 5000); return () => clearInterval(t); }, [filter]);

  const selectInstance = async (id: string) => {
    try {
      const d = await fetch(`${API}/history/instances/${id}`).then(r => r.json());
      setSelected(d);
    } catch {}
  };

  const submitVerification = async () => {
    await fetch(`${API}/history/verify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ instance_id: humanVerify.instanceId, verified_by: 'operator', verdict, notes }),
    });
    setHumanVerify({ show: false, instanceId: '' });
    load();
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <History className="w-5 h-5 text-sky-400" /> Object History & Memory
          </h2>
          <p className="text-xs text-slate-400 mt-1">Per-object identity tracking, defect history, pose history and human verification</p>
        </div>
        <button onClick={load} className="p-2 rounded bg-edge-850 border border-edge-700 text-slate-400 hover:text-slate-200">
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { label: 'Total Tracked', value: stats.total_tracked, color: 'text-sky-400' },
            { label: 'Nominal', value: stats.nominal, color: 'text-emerald-400' },
            { label: 'Defective', value: stats.defective, color: 'text-rose-400' },
            { label: 'Unknown', value: stats.unknown, color: 'text-slate-400' },
          ].map(({ label, value, color }) => (
            <div key={label} className="edge-panel p-4 text-center">
              <div className={`text-2xl font-bold font-mono ${color}`}>{value ?? 0}</div>
              <div className="text-[11px] text-slate-400 uppercase">{label}</div>
            </div>
          ))}
        </div>
      )}

      {/* Filters */}
      <div className="flex gap-3 items-center flex-wrap">
        <div className="flex items-center gap-2 text-xs font-mono">
          <Search className="w-4 h-4 text-slate-500" />
          <select
            value={filter.condition}
            onChange={e => setFilter(f => ({ ...f, condition: e.target.value }))}
            className="bg-edge-850 border border-edge-700 rounded px-2 py-1.5 text-slate-300 text-xs"
          >
            <option value="">All Conditions</option>
            <option value="nominal">Nominal</option>
            <option value="defective">Defective</option>
            <option value="marginal">Marginal</option>
          </select>
          <input
            placeholder="Filter by class..."
            value={filter.object_class}
            onChange={e => setFilter(f => ({ ...f, object_class: e.target.value }))}
            className="bg-edge-850 border border-edge-700 rounded px-2 py-1.5 text-slate-300 text-xs w-40"
          />
        </div>
        <span className="text-xs text-slate-500 font-mono">{instances.length} instances</span>
      </div>

      {/* Main layout: list + detail */}
      <div className="grid grid-cols-1 xl:grid-cols-5 gap-4">
        {/* Instance list */}
        <div className="xl:col-span-2 edge-panel p-0 overflow-hidden">
          <div className="p-3 border-b border-edge-800">
            <span className="text-xs font-mono text-slate-400 uppercase">Tracked Objects</span>
          </div>
          <div className="overflow-y-auto max-h-96">
            {instances.length === 0 ? (
              <p className="p-4 text-xs text-slate-500 italic">No tracked objects yet. Start Live Monitoring to begin tracking.</p>
            ) : (
              instances.map((inst) => (
                <button
                  key={inst.instance_id}
                  onClick={() => selectInstance(inst.instance_id)}
                  className={`w-full flex items-center justify-between p-3 border-b border-edge-800 hover:bg-edge-850 text-left transition-colors ${selected?.instance_id === inst.instance_id ? 'bg-sky-500/5' : ''}`}
                >
                  <div>
                    <div className="text-xs font-mono text-sky-400">{inst.instance_id}</div>
                    <div className="text-xs text-slate-300">{inst.object_class}</div>
                    <div className="text-[10px] text-slate-500">×{inst.observation_count} obs</div>
                  </div>
                  <div className="flex flex-col items-end gap-1">
                    <span className={`text-[10px] px-1.5 py-0.5 rounded border font-mono ${CONDITION_STYLE[inst.current_condition] || CONDITION_STYLE.unknown}`}>
                      {inst.current_condition}
                    </span>
                    {inst.known_defects?.length > 0 && (
                      <AlertTriangle className="w-3 h-3 text-rose-400" />
                    )}
                  </div>
                </button>
              ))
            )}
          </div>
        </div>

        {/* Detail panel */}
        <div className="xl:col-span-3 edge-panel p-5 space-y-4">
          {!selected ? (
            <div className="flex flex-col items-center justify-center h-48 text-slate-500 space-y-2">
              <Eye className="w-8 h-8" />
              <p className="text-xs">Select an object to view its full history</p>
            </div>
          ) : (
            <>
              <div className="flex items-start justify-between">
                <div>
                  <div className="text-sm font-bold text-white">{selected.object_class}</div>
                  <div className="text-xs font-mono text-sky-400">{selected.instance_id}</div>
                </div>
                <div className="flex gap-2">
                  <span className={`text-xs px-2 py-1 rounded border font-mono ${CONDITION_STYLE[selected.current_condition] || CONDITION_STYLE.unknown}`}>
                    {selected.current_condition}
                  </span>
                  <button
                    onClick={() => setHumanVerify({ show: true, instanceId: selected.instance_id })}
                    className="text-xs px-2 py-1 rounded bg-amber-500/20 border border-amber-500/40 text-amber-300 font-mono"
                  >
                    Verify
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-x-6 gap-y-1 text-xs font-mono">
                <div className="text-slate-500">First Seen</div><div className="text-slate-300">{selected.first_seen?.slice(0,19)}</div>
                <div className="text-slate-500">Last Seen</div><div className="text-slate-300">{selected.last_seen?.slice(0,19)}</div>
                <div className="text-slate-500">Observations</div><div className="text-sky-400">{selected.observation_count}</div>
                <div className="text-slate-500">Camera</div><div className="text-slate-300">{selected.camera_id}</div>
                <div className="text-slate-500">Identity</div><div className="text-slate-300">{selected.identity_confidence}</div>
                <div className="text-slate-500">Last Angle</div><div className="text-slate-300">{selected.last_known_angle != null ? `${selected.last_known_angle}°` : 'N/A'}</div>
              </div>

              {selected.known_defects?.length > 0 && (
                <div>
                  <div className="text-xs text-rose-400 font-mono uppercase mb-1">Known Defects</div>
                  <div className="flex flex-wrap gap-1.5">
                    {selected.known_defects.map((d: string) => (
                      <span key={d} className="text-[10px] px-1.5 py-0.5 rounded border border-rose-500/40 text-rose-400 font-mono">{d}</span>
                    ))}
                  </div>
                </div>
              )}

              {/* Recent observations */}
              <div>
                <div className="text-xs text-slate-400 font-mono uppercase mb-2">Recent Observations</div>
                <div className="space-y-1 max-h-48 overflow-y-auto">
                  {(selected.recent_observations || []).slice(0, 10).map((obs: any, i: number) => (
                    <div key={i} className="flex items-center gap-2 text-[10px] font-mono p-1.5 rounded bg-edge-850">
                      <span className="text-slate-500">#{obs.observation_id}</span>
                      <span className="text-slate-400">{obs.timestamp?.slice(11,19)}</span>
                      <span className="text-sky-300">conf:{(obs.confidence * 100).toFixed(0)}%</span>
                      {obs.defects?.length > 0 && <AlertTriangle className="w-3 h-3 text-rose-400" />}
                      {obs.pose?.['2d']?.orientation && <span className="text-violet-400">{obs.pose['2d'].orientation}</span>}
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Human Verification Modal */}
      {humanVerify.show && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
          <div className="edge-panel p-6 space-y-4 max-w-sm w-full border-amber-500/30">
            <h3 className="text-sm font-bold text-white">Human Verification — {humanVerify.instanceId}</h3>
            <div className="space-y-3 text-xs font-mono">
              <div>
                <label className="text-slate-400 block mb-1">Verdict</label>
                <select value={verdict} onChange={e => setVerdict(e.target.value)}
                  className="w-full bg-edge-850 border border-edge-700 rounded px-2 py-1.5 text-slate-300">
                  <option value="correct">Correct (nominal)</option>
                  <option value="defective">Defective</option>
                  <option value="uncertain">Uncertain</option>
                </select>
              </div>
              <div>
                <label className="text-slate-400 block mb-1">Notes</label>
                <input value={notes} onChange={e => setNotes(e.target.value)}
                  className="w-full bg-edge-850 border border-edge-700 rounded px-2 py-1.5 text-slate-300"
                  placeholder="Optional observation notes" />
              </div>
            </div>
            <div className="flex gap-2">
              <button onClick={submitVerification} className="flex-1 py-2 rounded bg-amber-500 text-edge-950 font-bold text-xs">Submit</button>
              <button onClick={() => setHumanVerify({ show: false, instanceId: '' })} className="flex-1 py-2 rounded bg-edge-850 border border-edge-700 text-slate-300 text-xs">Cancel</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
