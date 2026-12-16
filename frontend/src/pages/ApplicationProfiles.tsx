import React, { useEffect, useState } from 'react';
import { Layers, CheckCircle, AlertTriangle, Clock, Zap, RefreshCw } from 'lucide-react';

const API = '/api';

export const ApplicationProfiles: React.FC = () => {
  const [profiles, setProfiles] = useState<any[]>([]);
  const [activeId, setActiveId] = useState<string>('smart_traffic');
  const [activating, setActivating] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);

  const load = async () => {
    try {
      const r = await fetch(`${API}/profiles`);
      const d = await r.json();
      setProfiles(d.profiles || []);
      setActiveId(d.active_profile_id || 'smart_traffic');
    } catch {}
  };

  useEffect(() => { load(); }, []);

  const activate = async (profileId: string) => {
    setActivating(profileId);
    try {
      const r = await fetch(`${API}/profiles/activate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ profile_id: profileId }),
      });
      const d = await r.json();
      if (d.success) {
        setActiveId(profileId);
        setMsg(`✅ ${d.active_profile?.name} activated — goal engine configured`);
        setTimeout(() => setMsg(null), 4000);
      }
    } catch {}
    setActivating(null);
  };

  const capBadge = (label: string, color: string) => (
    <span key={label} className={`text-[10px] font-mono px-1.5 py-0.5 rounded border ${color}`}>{label}</span>
  );

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Layers className="w-5 h-5 text-sky-400" /> Application Profiles
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Switch deployment context — each profile configures AI goals, detection classes, pose, defect and robotics capabilities.
          </p>
        </div>
        <button onClick={load} className="p-2 rounded bg-edge-850 border border-edge-700 text-slate-400 hover:text-slate-200">
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      {msg && (
        <div className="p-3 rounded bg-teal-500/10 border border-teal-500/30 text-teal-300 text-xs font-mono">{msg}</div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {profiles.map((p) => {
          const isActive = p.profile_id === activeId;
          const isLoading = activating === p.profile_id;
          return (
            <div
              key={p.profile_id}
              className={`edge-panel p-5 space-y-3 cursor-pointer transition-all border ${
                isActive
                  ? 'border-sky-500/60 bg-sky-500/5 shadow-lg shadow-sky-500/10'
                  : 'border-edge-800 hover:border-edge-600'
              }`}
              onClick={() => !isActive && activate(p.profile_id)}
            >
              {/* Header */}
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-2">
                  <span className="text-2xl">{p.icon}</span>
                  <div>
                    <div className="text-sm font-semibold text-white">{p.name}</div>
                    {isActive && (
                      <div className="flex items-center gap-1 text-[10px] text-sky-400 font-mono">
                        <CheckCircle className="w-3 h-3" /> ACTIVE
                      </div>
                    )}
                  </div>
                </div>
                {!isActive && (
                  <button
                    onClick={(e) => { e.stopPropagation(); activate(p.profile_id); }}
                    disabled={!!isLoading}
                    className="text-[10px] px-2 py-1 rounded bg-sky-500/20 border border-sky-500/40 text-sky-300 hover:bg-sky-500/30 disabled:opacity-50 font-mono"
                  >
                    {isLoading ? '...' : 'ACTIVATE'}
                  </button>
                )}
              </div>

              <p className="text-xs text-slate-400 leading-relaxed">{p.description}</p>

              {/* Capabilities */}
              <div className="flex flex-wrap gap-1.5">
                {p.enable_pose && capBadge('POSE', 'border-violet-500/40 text-violet-400')}
                {p.enable_defect && capBadge('DEFECT', 'border-rose-500/40 text-rose-400')}
                {p.enable_tracking && capBadge('TRACKING', 'border-teal-500/40 text-teal-400')}
                {p.enable_robotics && capBadge('ROBOTICS', 'border-amber-500/40 text-amber-400')}
              </div>

              {/* Config summary */}
              <div className="grid grid-cols-2 gap-x-3 gap-y-1 text-[11px] font-mono">
                <div className="text-slate-500">Mode</div>
                <div className="text-slate-300">{p.transmission_mode === 'goal_oriented' ? 'Goal-Oriented' : 'Traditional'}</div>
                <div className="text-slate-500">Protocol</div>
                <div className="text-slate-300">{p.protocol}</div>
                <div className="text-slate-500">Confidence</div>
                <div className="text-slate-300">{(p.confidence_threshold * 100).toFixed(0)}%</div>
                <div className="text-slate-500">Goals</div>
                <div className="text-slate-300 truncate">{p.ai_goals?.join(', ')}</div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
