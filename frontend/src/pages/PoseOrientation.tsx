import React, { useEffect, useState } from 'react';
import { Compass, RotateCcw, Move, RefreshCw, AlertCircle } from 'lucide-react';

const API = '/api';

const ORIENTATION_ICON: Record<string, string> = {
  upright: '↑',
  horizontal: '→',
  vertical: '↓',
  tilted_left: '↖',
  tilted_right: '↗',
  upside_down: '↓↓',
  heavily_tilted: '⚠',
  unknown: '?',
};

const ORIENTATION_COLOR: Record<string, string> = {
  upright: 'text-emerald-400',
  horizontal: 'text-sky-400',
  vertical: 'text-teal-400',
  tilted_left: 'text-amber-400',
  tilted_right: 'text-amber-400',
  upside_down: 'text-rose-400',
  heavily_tilted: 'text-rose-500',
  unknown: 'text-slate-500',
};

export const PoseOrientation: React.FC = () => {
  const [instances, setInstances] = useState<any[]>([]);
  const [stats, setStats] = useState<any>(null);

  const load = async () => {
    try {
      const [s, inst] = await Promise.all([
        fetch(`${API}/history/stats`).then(r => r.json()),
        fetch(`${API}/history/instances?limit=50`).then(r => r.json()),
      ]);
      setStats(s);
      setInstances((inst.instances || []).filter((i: any) => i.last_known_angle != null || i.pose_history?.length > 0));
    } catch {}
  };

  useEffect(() => { load(); const t = setInterval(load, 4000); return () => clearInterval(t); }, []);

  // Gather all pose entries from recent observations
  const poseEntries: any[] = [];
  instances.forEach(inst => {
    (inst.pose_history || []).forEach((ph: any) => {
      poseEntries.push({
        instance_id: inst.instance_id,
        object_class: inst.object_class,
        ...ph.pose,
        timestamp: ph.timestamp,
      });
    });
  });
  poseEntries.sort((a, b) => b.timestamp?.localeCompare(a.timestamp || '') || 0);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Compass className="w-5 h-5 text-sky-400" /> Pose & Orientation Intelligence
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            2D center coordinates, rotation angle, tilt, and orientation label per object.
            3D coordinates only when calibrated depth is available.
          </p>
        </div>
        <button onClick={load} className="p-2 rounded bg-edge-850 border border-edge-700 text-slate-400 hover:text-slate-200">
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      {/* Disclaimer */}
      <div className="flex items-start gap-2 p-3 rounded bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs">
        <AlertCircle className="w-4 h-4 mt-0.5 flex-shrink-0" />
        <span>
          <strong>Note:</strong> 3D coordinates require calibrated camera intrinsics and depth sensor data.
          Without calibration, only 2D image-plane coordinates and rotation angles are reported.
        </span>
      </div>

      {/* Object orientation grid */}
      <div className="edge-panel p-5 space-y-4">
        <h3 className="text-sm font-semibold text-white flex items-center gap-2">
          <RotateCcw className="w-4 h-4 text-violet-400" /> Live Orientation Status
        </h3>
        {instances.length === 0 ? (
          <p className="text-xs text-slate-500 italic">No objects with pose data yet. Enable pose estimation in Industrial config and start detection.</p>
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-4 gap-3">
            {instances.map((inst) => {
              const ph = inst.pose_history?.[inst.pose_history.length - 1];
              const p2d = ph?.pose?.['2d'] || ph?.pose;
              const orientation = p2d?.orientation || 'unknown';
              const angle = p2d?.angle_deg ?? inst.last_known_angle;
              return (
                <div key={inst.instance_id} className="edge-panel p-4 space-y-2 border-edge-700">
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="text-xs font-mono text-sky-400">{inst.instance_id}</div>
                      <div className="text-xs text-slate-300">{inst.object_class}</div>
                    </div>
                    <span className={`text-2xl font-mono ${ORIENTATION_COLOR[orientation] || 'text-slate-400'}`}>
                      {ORIENTATION_ICON[orientation] || '?'}
                    </span>
                  </div>

                  {/* Angle dial visualization */}
                  <div className="flex items-center gap-2">
                    <div className="relative w-10 h-10">
                      <svg viewBox="0 0 40 40" className="w-full h-full">
                        <circle cx="20" cy="20" r="16" fill="none" stroke="#334155" strokeWidth="2" />
                        {angle != null && (
                          <line
                            x1="20" y1="20"
                            x2={20 + 14 * Math.sin((angle * Math.PI) / 180)}
                            y2={20 - 14 * Math.cos((angle * Math.PI) / 180)}
                            stroke={ORIENTATION_COLOR[orientation]?.replace('text-', 'stroke-') || '#94a3b8'}
                            strokeWidth="2" strokeLinecap="round"
                          />
                        )}
                        <circle cx="20" cy="20" r="2" fill="#94a3b8" />
                      </svg>
                    </div>
                    <div className="text-xs font-mono space-y-0.5">
                      <div><span className="text-slate-500">angle:</span> <span className="text-white">{angle != null ? `${angle.toFixed(1)}°` : 'N/A'}</span></div>
                      <div><span className="text-slate-500">tilt:</span> <span className="text-slate-300">{p2d?.tilt || 'N/A'}</span></div>
                      <div className={`text-[10px] ${ORIENTATION_COLOR[orientation] || 'text-slate-400'}`}>{orientation}</div>
                    </div>
                  </div>

                  {/* Center position */}
                  {p2d?.center_x != null && (
                    <div className="text-[10px] font-mono text-slate-500">
                      center: ({p2d.center_x.toFixed(0)}, {p2d.center_y.toFixed(0)})
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Pose history table */}
      <div className="edge-panel p-5 space-y-3">
        <h3 className="text-sm font-semibold text-white flex items-center gap-2">
          <Move className="w-4 h-4 text-teal-400" /> Pose Measurement Log
        </h3>
        {poseEntries.length === 0 ? (
          <p className="text-xs text-slate-500 italic">No pose measurements recorded yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-xs font-mono">
              <thead>
                <tr className="text-slate-500 uppercase text-[10px] border-b border-edge-800">
                  <th className="text-left pb-2">Time</th>
                  <th className="text-left pb-2">Instance</th>
                  <th className="text-left pb-2">Class</th>
                  <th className="text-left pb-2">Center (px)</th>
                  <th className="text-left pb-2">Angle</th>
                  <th className="text-left pb-2">Orientation</th>
                  <th className="text-left pb-2">Tilt</th>
                  <th className="text-left pb-2">3D</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-edge-800">
                {poseEntries.slice(0, 30).map((p, i) => (
                  <tr key={i} className="hover:bg-edge-850">
                    <td className="py-1.5 text-slate-500">{p.timestamp?.slice(11,19)}</td>
                    <td className="py-1.5 text-sky-400">{p.instance_id}</td>
                    <td className="py-1.5 text-slate-300">{p.object_class}</td>
                    <td className="py-1.5 text-slate-300">({p.center_x?.toFixed(0)}, {p.center_y?.toFixed(0)})</td>
                    <td className="py-1.5 text-violet-300">{p.angle_deg != null ? `${p.angle_deg.toFixed(1)}°` : 'N/A'}</td>
                    <td className={`py-1.5 ${ORIENTATION_COLOR[p.orientation] || 'text-slate-400'}`}>{p.orientation || 'N/A'}</td>
                    <td className="py-1.5 text-slate-400">{p.tilt || 'N/A'}</td>
                    <td className="py-1.5 text-slate-500">{p.z_3d_m != null ? `${p.z_3d_m.toFixed(2)}m` : 'N/A (no depth)'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
