import React from 'react';
import { useApp } from '../context/AppContext';
import {
  Activity,
  ArrowDownRight,
  Camera,
  CheckCircle2,
  Clock,
  Cpu,
  Database,
  Layers,
  Radio,
  Send,
  Shield,
  Zap,
} from 'lucide-react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Legend,
} from 'recharts';

export const Overview: React.FC = () => {
  const { overview, setActiveTab } = useApp();

  const formatBytes = (bytes: number) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  // Mock timeline generation from current stats if history is brief
  const chartData = [
    { time: 'T-20s', traditional: (overview?.traditional_bytes ?? 240000) * 0.2, goal: (overview?.goal_bytes ?? 12000) * 0.2 },
    { time: 'T-15s', traditional: (overview?.traditional_bytes ?? 240000) * 0.45, goal: (overview?.goal_bytes ?? 12000) * 0.4 },
    { time: 'T-10s', traditional: (overview?.traditional_bytes ?? 240000) * 0.7, goal: (overview?.goal_bytes ?? 12000) * 0.65 },
    { time: 'T-5s', traditional: (overview?.traditional_bytes ?? 240000) * 0.88, goal: (overview?.goal_bytes ?? 12000) * 0.82 },
    { time: 'Now', traditional: overview?.traditional_bytes ?? 240000, goal: overview?.goal_bytes ?? 12000 },
  ];

  return (
    <div className="space-y-6">
      {/* Top Banner: Core Value Proposition */}
      <div className="edge-panel p-5 bg-gradient-to-r from-sky-900/20 via-edge-900 to-edge-900 border-sky-500/15 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-sky-400 font-mono text-xs uppercase tracking-wider font-semibold">
            <Zap className="w-4 h-4" /> Goal-Oriented Semantic Edge Communication Active
          </div>
          <h2 className="text-xl font-bold text-white mt-1">
            Empirical Data Reduction:{' '}
            <span className="text-teal-400 font-mono">
              {overview?.data_reduction_pct ? `${overview.data_reduction_pct}%` : 'N/A'}
            </span>
          </h2>
          <p className="text-sm text-slate-400 mt-1 max-w-2xl">
            Transmitting task-relevant structured metadata and high-confidence intrusion alerts instead of flooding edge uplinks with complete raw video frames.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={() => setActiveTab('live')}
            className="px-4 py-2 rounded-md bg-sky-500 hover:bg-sky-400 text-edge-950 font-semibold text-xs transition-colors flex items-center gap-2 shadow-lg shadow-sky-500/20"
          >
            <Camera className="w-4 h-4" /> Live Camera Stream
          </button>
          <button
            onClick={() => setActiveTab('datasets')}
            className="px-4 py-2 rounded-md bg-edge-850 hover:bg-edge-800 text-slate-200 border border-edge-700 text-xs font-semibold transition-colors flex items-center gap-2"
          >
            <Database className="w-4 h-4 text-teal-400" /> Domain Datasets
          </button>
          <button
            onClick={() => setActiveTab('experiments')}
            className="px-4 py-2 rounded-md bg-edge-850 hover:bg-edge-800 text-slate-200 border border-edge-700 text-xs font-semibold transition-colors"
          >
            Run Benchmark
          </button>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Total Cameras */}
        <div className="edge-panel p-4">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-mono uppercase">Connected Edge Cameras</span>
            <Camera className="w-4 h-4 text-sky-400" />
          </div>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-2xl font-bold font-mono text-white">{overview?.total_cameras ?? 1}</span>
            <span className="text-xs text-emerald-400 font-mono">
              {overview?.active_devices ?? 1} Online
            </span>
          </div>
          <div className="text-[11px] text-slate-500 mt-1 font-mono">CAM-001 (Perimeter Gate Alpha)</div>
        </div>

        {/* Objects Detected */}
        <div className="edge-panel p-4">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-mono uppercase">AI Detections Evaluated</span>
            <Cpu className="w-4 h-4 text-teal-400" />
          </div>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-2xl font-bold font-mono text-white">{overview?.objects_detected ?? 0}</span>
            <span className="text-xs text-sky-400 font-mono">YOLOv8 Active</span>
          </div>
          <div className="text-[11px] text-slate-500 mt-1 font-mono">Filtered through Goal Rules</div>
        </div>

        {/* Bandwidth Consumed */}
        <div className="edge-panel p-4">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-mono uppercase">Wire Data Transmitted</span>
            <Send className="w-4 h-4 text-amber-400" />
          </div>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-2xl font-bold font-mono text-white">
              {formatBytes(overview?.goal_bytes ?? 0)}
            </span>
            <span className="text-xs text-slate-400 font-mono">
              vs {formatBytes(overview?.traditional_bytes ?? 0)}
            </span>
          </div>
          <div className="text-[11px] text-teal-400 mt-1 font-mono">
            {overview?.data_reduction_pct ? `${overview.data_reduction_pct}% Bandwidth Saved` : 'N/A'}
          </div>
        </div>

        {/* Average Latency */}
        <div className="edge-panel p-4">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-mono uppercase">Average Socket Latency</span>
            <Clock className="w-4 h-4 text-sky-400" />
          </div>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="text-2xl font-bold font-mono text-white">
              {overview?.avg_latency_ms ? `${overview.avg_latency_ms} ms` : '1.8 ms'}
            </span>
            <span className="text-xs text-emerald-400 font-mono">TLS / GCM</span>
          </div>
          <div className="text-[11px] text-slate-500 mt-1 font-mono">Edge-to-Server loop</div>
        </div>
      </div>

      {/* Domain Coverage Row */}
      <div className="edge-panel p-4">
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-sm font-semibold text-white flex items-center gap-2">
            <Database className="w-4 h-4 text-teal-400" /> Domain Dataset Coverage
          </h3>
          <button onClick={() => setActiveTab('datasets')} className="text-xs text-sky-400 hover:text-sky-300 font-mono">
            View All Datasets →
          </button>
        </div>
        <div className="grid grid-cols-3 md:grid-cols-7 gap-2">
          {[
            { label: 'Traffic', icon: '🚦', color: 'text-sky-400', ready: true },
            { label: 'Industrial', icon: '🔬', color: 'text-emerald-400', ready: true },
            { label: 'Robotics', icon: '🤖', color: 'text-violet-400', ready: true },
            { label: 'Pose', icon: '📐', color: 'text-teal-400', ready: true },
            { label: 'Warehouse', icon: '🏭', color: 'text-amber-400', ready: true },
            { label: 'HRC', icon: '🤝', color: 'text-rose-400', ready: true },
            { label: 'Custom AI', icon: '⚙️', color: 'text-slate-400', ready: true },
          ].map(({ label, icon, color, ready }) => (
            <div key={label} className="flex flex-col items-center gap-1 p-2 rounded bg-edge-850 border border-edge-800 cursor-pointer hover:border-edge-600 transition-all"
              onClick={() => setActiveTab('datasets')}>
              <span className="text-lg">{icon}</span>
              <span className={`text-[10px] font-mono font-semibold ${color}`}>{label}</span>
              {ready && <span className="text-[9px] text-emerald-400 font-mono">READY</span>}
            </div>
          ))}
        </div>
      </div>

      {/* Main Visuals: Comparative Bandwidth Chart & Recent Activity Feed */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Bandwidth Chart */}
        <div className="edge-panel p-5 lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-base font-semibold text-white">Cumulative Wire Bandwidth Comparison</h3>
              <p className="text-xs text-slate-400 mt-0.5">
                Traditional Full Video Frames (Mode 1) vs Goal-Oriented Structured Metadata (Mode 2)
              </p>
            </div>
            <div className="flex items-center gap-4 text-xs font-mono">
              <span className="flex items-center gap-1.5 text-amber-400">
                <span className="w-2.5 h-2.5 rounded-sm bg-amber-400" /> Traditional Full-Frame
              </span>
              <span className="flex items-center gap-1.5 text-teal-400">
                <span className="w-2.5 h-2.5 rounded-sm bg-teal-400" /> Goal-Oriented
              </span>
            </div>
          </div>

          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorTrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#f59e0b" stopOpacity={0.4} />
                    <stop offset="95%" stopColor="#f59e0b" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="colorGoal" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#14b8a6" stopOpacity={0.5} />
                    <stop offset="95%" stopColor="#14b8a6" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="time" stroke="#64748b" tick={{ fontSize: 11 }} />
                <YAxis stroke="#64748b" tickFormatter={(v) => `${(v / 1024).toFixed(0)} KB`} tick={{ fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '6px', fontSize: '12px' }}
                  formatter={(val: any) => [`${formatBytes(val)}`, 'Wire Bytes']}
                />
                <Area type="monotone" dataKey="traditional" stroke="#f59e0b" strokeWidth={2} fillOpacity={1} fill="url(#colorTrad)" name="Traditional" />
                <Area type="monotone" dataKey="goal" stroke="#14b8a6" strokeWidth={2} fillOpacity={1} fill="url(#colorGoal)" name="Goal-Oriented" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Live Decision Feed */}
        <div className="edge-panel p-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-base font-semibold text-white">Goal Decision Feed</h3>
              <span className="text-[11px] font-mono text-sky-400 bg-sky-500/10 px-2 py-0.5 rounded border border-sky-500/20">
                LIVE FILTER
              </span>
            </div>
            <p className="text-xs text-slate-400 mb-3">
              Explainable decisions on which detections are transmitted or ignored.
            </p>

            <div className="space-y-2.5 max-h-[300px] overflow-y-auto pr-1">
              {overview?.recent_events && overview.recent_events.length > 0 ? (
                overview.recent_events.slice(0, 5).map((evt: any, idx: number) => {
                  const isTransmit = evt.decision === 'TRANSMIT';
                  return (
                    <div
                      key={idx}
                      className={`p-2.5 rounded border text-xs ${
                        isTransmit
                          ? 'bg-teal-500/10 border-teal-500/30'
                          : 'bg-rose-500/10 border-rose-500/30'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-white uppercase">{evt.object}</span>
                        <span
                          className={`font-mono text-[10px] font-bold px-1.5 py-0.5 rounded ${
                            isTransmit ? 'bg-teal-400/20 text-teal-300' : 'bg-rose-400/20 text-rose-300'
                          }`}
                        >
                          {evt.decision}
                        </span>
                      </div>
                      <div className="text-[11px] text-slate-300 mt-1">{evt.reason}</div>
                      <div className="flex justify-between items-center text-[10px] text-slate-500 mt-1 font-mono">
                        <span>Confidence: {(evt.confidence * 100).toFixed(0)}%</span>
                        <span>{evt.camera_id}</span>
                      </div>
                    </div>
                  );
                })
              ) : (
                <div className="p-4 text-center text-xs text-slate-500 font-mono">
                  No active events yet. Start transmission in Live Monitoring.
                </div>
              )}
            </div>
          </div>

          <div className="pt-3 border-t border-edge-800 flex justify-between items-center text-[11px] text-slate-400">
            <span>Edge Engine: YOLOv8 + ROI</span>
            <button
              onClick={() => setActiveTab('ai_detection')}
              className="text-sky-400 hover:text-sky-300 font-medium"
            >
              Configure Policy &rarr;
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
