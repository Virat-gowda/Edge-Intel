import React, { useEffect, useState } from 'react';
import { Bot, Play, Trash2, RefreshCw, Sliders, CheckCircle2, XCircle, AlertTriangle, Clock } from 'lucide-react';

const API = '/api';

const ACTION_COLOR: Record<string, string> = {
  PICK: 'text-sky-400 border-sky-500/40 bg-sky-500/10',
  PLACE: 'text-teal-400 border-teal-500/40 bg-teal-500/10',
  REJECT: 'text-rose-400 border-rose-500/40 bg-rose-500/10',
  INSPECT: 'text-violet-400 border-violet-500/40 bg-violet-500/10',
  WAIT: 'text-slate-400 border-slate-500/40 bg-slate-500/10',
  REQUEST_HUMAN_REVIEW: 'text-amber-400 border-amber-500/40 bg-amber-500/10',
  HOME: 'text-slate-300 border-slate-600/40 bg-slate-600/10',
};

const STATUS_ICON: Record<string, React.ReactNode> = {
  PENDING: <Clock className="w-3 h-3 text-slate-400" />,
  COMPLETED: <CheckCircle2 className="w-3 h-3 text-emerald-400" />,
  FAILED: <XCircle className="w-3 h-3 text-rose-400" />,
  AWAITING_REVIEW: <AlertTriangle className="w-3 h-3 text-amber-400" />,
  IN_PROGRESS: <div className="w-3 h-3 rounded-full bg-sky-400 animate-pulse" />,
};

export const Robotics: React.FC = () => {
  const [status, setStatus] = useState<any>(null);
  const [tasks, setTasks] = useState<any[]>([]);
  const [config, setConfig] = useState({ enabled: true, auto_execute: false, min_action_confidence: 0.70 });
  const [configOpen, setConfigOpen] = useState(false);
  const [executing, setExecuting] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);

  const load = async () => {
    try {
      const [s, t] = await Promise.all([
        fetch(`${API}/robotics/status`).then(r => r.json()),
        fetch(`${API}/robotics/tasks?limit=50`).then(r => r.json()),
      ]);
      setStatus(s);
      setTasks(t.tasks || []);
    } catch {}
  };

  useEffect(() => { load(); const t = setInterval(load, 3000); return () => clearInterval(t); }, []);

  const executeTask = async (taskId: string) => {
    setExecuting(taskId);
    try {
      const r = await fetch(`${API}/robotics/execute`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ task_id: taskId }),
      });
      const d = await r.json();
      setMsg(d.result?.outcome ? `Task executed: ${d.result.outcome}` : 'Execution error');
      setTimeout(() => setMsg(null), 3000);
      load();
    } catch {}
    setExecuting(null);
  };

  const clearQueue = async () => {
    await fetch(`${API}/robotics/queue`, { method: 'DELETE' });
    load();
  };

  const saveConfig = async () => {
    await fetch(`${API}/robotics/config`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
    setConfigOpen(false);
    load();
  };

  const stats = status?.stats || {};
  const adapter = status?.adapter || {};
  const workspace = status?.workspace || {};

  const pendingTasks = tasks.filter(t => t.status === 'PENDING');
  const historyTasks = tasks.filter(t => t.status !== 'PENDING');

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Bot className="w-5 h-5 text-sky-400" /> Robotics Integration
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Simulated robot task generation, workspace validation and execution history.
            Connect ROS2/MQTT/OPC-UA adapters for real hardware.
          </p>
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

      {msg && <div className="p-3 rounded bg-teal-500/10 border border-teal-500/30 text-teal-300 text-xs font-mono">{msg}</div>}

      {/* Config */}
      {configOpen && (
        <div className="edge-panel p-5 space-y-4 border-sky-500/30">
          <h3 className="text-sm font-semibold text-sky-400">Robot Configuration</h3>
          <div className="grid grid-cols-2 gap-4 text-xs font-mono">
            {[
              { key: 'enabled', label: 'Robot Enabled' },
              { key: 'auto_execute', label: 'Auto-Execute PICK Tasks' },
            ].map(({ key, label }) => (
              <label key={key} className="flex items-center gap-2 cursor-pointer">
                <input type="checkbox" checked={(config as any)[key]}
                  onChange={e => setConfig(c => ({ ...c, [key]: e.target.checked }))} />
                <span className="text-slate-300">{label}</span>
              </label>
            ))}
            <div>
              <label className="text-slate-400 block mb-1">Min Confidence for Action</label>
              <input type="range" min={0.3} max={0.99} step={0.05}
                value={config.min_action_confidence}
                onChange={e => setConfig(c => ({ ...c, min_action_confidence: parseFloat(e.target.value) }))}
                className="w-full" />
              <span className="text-sky-400">{(config.min_action_confidence * 100).toFixed(0)}%</span>
            </div>
          </div>
          <button onClick={saveConfig} className="px-4 py-2 rounded bg-sky-500 text-edge-950 font-bold text-xs">Apply</button>
        </div>
      )}

      {/* Status + Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Total Tasks', value: stats.total_tasks ?? 0, color: 'text-sky-400' },
          { label: 'Completed', value: stats.completed ?? 0, color: 'text-emerald-400' },
          { label: 'Failed', value: stats.failed ?? 0, color: 'text-rose-400' },
          { label: 'In Queue', value: stats.pending_in_queue ?? 0, color: 'text-amber-400' },
        ].map(({ label, value, color }) => (
          <div key={label} className="edge-panel p-4 text-center">
            <div className={`text-2xl font-bold font-mono ${color}`}>{value}</div>
            <div className="text-[11px] text-slate-400 uppercase">{label}</div>
          </div>
        ))}
      </div>

      {/* Adapter status */}
      <div className="edge-panel p-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Bot className="w-5 h-5 text-sky-400" />
          <div>
            <div className="text-sm font-mono text-white">{adapter.adapter || 'SIMULATED_ROBOT_v1'}</div>
            <div className="text-xs text-slate-500">Workspace: X [{workspace.image_x?.[0]},{workspace.image_x?.[1]}] Y [{workspace.image_y?.[0]},{workspace.image_y?.[1]}] px</div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className={`w-2 h-2 rounded-full ${adapter.connected ? 'bg-emerald-400 animate-pulse' : 'bg-rose-400'}`} />
          <span className={`text-xs font-mono ${adapter.connected ? 'text-emerald-400' : 'text-rose-400'}`}>
            {adapter.connected ? 'CONNECTED' : 'OFFLINE'}
          </span>
        </div>
      </div>

      {/* Task queue */}
      <div className="edge-panel p-5 space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-white flex items-center gap-2">
            <Clock className="w-4 h-4 text-amber-400" /> Pending Queue ({pendingTasks.length})
          </h3>
          {pendingTasks.length > 0 && (
            <button onClick={clearQueue} className="text-xs flex items-center gap-1 px-2 py-1 rounded bg-rose-500/10 border border-rose-500/30 text-rose-400 hover:bg-rose-500/20">
              <Trash2 className="w-3 h-3" /> Clear All
            </button>
          )}
        </div>
        {pendingTasks.length === 0 ? (
          <p className="text-xs text-slate-500 italic">No pending tasks. Activate Robotic Pick and Place profile to generate tasks from detections.</p>
        ) : (
          <div className="space-y-2">
            {pendingTasks.map((task) => (
              <div key={task.task_id} className={`flex items-center justify-between p-3 rounded border ${task.validation_passed ? 'border-edge-700 bg-edge-850' : 'border-rose-500/20 bg-rose-500/5'}`}>
                <div className="flex items-center gap-3">
                  <span className={`text-[10px] px-1.5 py-0.5 rounded border font-mono ${ACTION_COLOR[task.action] || ACTION_COLOR.WAIT}`}>{task.action}</span>
                  <div className="text-xs font-mono">
                    <div className="text-sky-400">{task.task_id}</div>
                    <div className="text-slate-400">{task.object_class} · ({task.position?.x?.toFixed(0)}, {task.position?.y?.toFixed(0)}) · {(task.confidence * 100).toFixed(0)}% conf</div>
                  </div>
                </div>
                {!task.validation_passed ? (
                  <span className="text-xs text-rose-400 font-mono">INVALID</span>
                ) : (
                  <button
                    onClick={() => executeTask(task.task_id)}
                    disabled={executing === task.task_id}
                    className="flex items-center gap-1 text-xs px-2 py-1 rounded bg-sky-500/20 border border-sky-500/40 text-sky-300 hover:bg-sky-500/30 disabled:opacity-50"
                  >
                    <Play className="w-3 h-3" /> {executing === task.task_id ? '...' : 'Execute'}
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Execution history */}
      <div className="edge-panel p-5 space-y-3">
        <h3 className="text-sm font-semibold text-white">Execution History</h3>
        {historyTasks.length === 0 ? (
          <p className="text-xs text-slate-500 italic">No executed tasks yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-xs font-mono">
              <thead>
                <tr className="text-slate-500 uppercase text-[10px] border-b border-edge-800">
                  <th className="text-left pb-2">Task ID</th>
                  <th className="text-left pb-2">Action</th>
                  <th className="text-left pb-2">Object</th>
                  <th className="text-left pb-2">Status</th>
                  <th className="text-left pb-2">Outcome</th>
                  <th className="text-left pb-2">Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-edge-800">
                {historyTasks.slice(0, 30).map((task) => {
                  const outcome = task.execution_log?.[0]?.outcome;
                  const execTime = task.execution_log?.[0]?.execution_time_ms;
                  return (
                    <tr key={task.task_id} className="hover:bg-edge-850">
                      <td className="py-1.5 text-sky-400">{task.task_id}</td>
                      <td className="py-1.5">
                        <span className={`text-[10px] px-1 py-0.5 rounded border ${ACTION_COLOR[task.action] || ''}`}>{task.action}</span>
                      </td>
                      <td className="py-1.5 text-slate-300">{task.object_class}</td>
                      <td className="py-1.5">
                        <div className="flex items-center gap-1">
                          {STATUS_ICON[task.status] || <Clock className="w-3 h-3" />}
                          <span className="text-slate-400">{task.status}</span>
                        </div>
                      </td>
                      <td className="py-1.5 text-slate-400">{outcome || '—'}</td>
                      <td className="py-1.5 text-slate-500">{execTime ? `${execTime.toFixed(0)}ms` : '—'}</td>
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
