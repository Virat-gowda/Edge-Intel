import React, { useState, useEffect } from 'react';
import { api, ExperimentItem } from '../services/api';
import { useApp } from '../context/AppContext';
import {
  FlaskConical,
  Play,
  Download,
  FileSpreadsheet,
  Clock,
  ArrowDownRight,
  Shield,
  Activity,
  Layers,
} from 'lucide-react';

export const Experiments: React.FC = () => {
  const { showToast } = useApp();
  const [history, setHistory] = useState<ExperimentItem[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [isRunning, setIsRunning] = useState<boolean>(false);

  // Form states
  const [name, setName] = useState<string>('Perimeter Security Benchmark #1');
  const [videoSource, setVideoSource] = useState<string>('sample');
  const [goalType, setGoalType] = useState<string>('restricted_zone');
  const [protocol, setProtocol] = useState<string>('TCP');
  const [duration, setDuration] = useState<number>(3); // seconds (~45 frames)
  const [simulatedDelay, setSimulatedDelay] = useState<number>(0);
  const [simulatedLoss, setSimulatedLoss] = useState<number>(0);
  const [notes, setNotes] = useState<string>('Standard 640x480 traffic evaluation');

  const fetchHistory = async () => {
    setIsLoading(true);
    try {
      const data = await api.getExperimentHistory();
      setHistory(data);
    } catch (e) {
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const handleRunExperiment = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsRunning(true);
    showToast('Executing comparative experiment. Running Pass 1 & Pass 2...');

    try {
      const result = await api.runExperiment({
        name,
        video_source: videoSource,
        goal_type: goalType,
        protocol,
        duration_sec: duration,
        simulated_delay_ms: simulatedDelay,
        simulated_loss_pct: simulatedLoss,
        notes,
      });
      showToast(`Experiment completed! Data Reduction: ${result.data_reduction_pct}%`);
      fetchHistory();
    } catch (err: any) {
      showToast(err.message || 'Experiment execution failed');
    } finally {
      setIsRunning(false);
    }
  };

  const handleDownloadCsv = () => {
    window.open(api.exportCsvUrl, '_blank');
  };

  return (
    <div className="space-y-6">
      {/* Top Banner & Launch Form */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Launch Form */}
        <div className="edge-panel p-5 lg:col-span-1 space-y-4">
          <div className="pb-3 border-b border-edge-800">
            <h3 className="text-base font-bold text-white font-mono uppercase flex items-center gap-2">
              <FlaskConical className="w-5 h-5 text-sky-400" /> New Benchmark Run
            </h3>
            <p className="text-xs text-slate-400 mt-1">
              Runs identical video frames through both Mode 1 and Mode 2 under identical network constraints.
            </p>
          </div>

          <form onSubmit={handleRunExperiment} className="space-y-3 text-xs font-mono">
            <div>
              <label className="text-slate-400 block mb-1">Experiment Name</label>
              <input
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
                className="w-full bg-edge-850 border border-edge-700 text-slate-200 rounded px-2.5 py-1.5 focus:border-sky-500 focus:outline-none"
              />
            </div>

            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="text-slate-400 block mb-1">Video Dataset</label>
                <select
                  value={videoSource}
                  onChange={(e) => setVideoSource(e.target.value)}
                  className="w-full bg-edge-850 border border-edge-700 text-slate-200 rounded px-2 py-1.5 focus:outline-none"
                >
                  <option value="sample">Synthetic Sample</option>
                  <option value="sample_data/traffic_sample.mp4">Traffic MP4</option>
                </select>
              </div>

              <div>
                <label className="text-slate-400 block mb-1">Protocol</label>
                <select
                  value={protocol}
                  onChange={(e) => setProtocol(e.target.value)}
                  className="w-full bg-edge-850 border border-edge-700 text-slate-200 rounded px-2 py-1.5 focus:outline-none"
                >
                  <option value="TCP">TCP (TLS)</option>
                  <option value="UDP">UDP (AES-GCM)</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="text-slate-400 block mb-1">Goal Preset</label>
                <select
                  value={goalType}
                  onChange={(e) => setGoalType(e.target.value)}
                  className="w-full bg-edge-850 border border-edge-700 text-slate-200 rounded px-2 py-1.5 focus:outline-none"
                >
                  <option value="restricted_zone">Restricted Zone</option>
                  <option value="vehicle_detection">Vehicle Detection</option>
                  <option value="people_counting">People Counting</option>
                  <option value="intrusion_detection">Intrusion Alert</option>
                </select>
              </div>

              <div>
                <label className="text-slate-400 block mb-1">Duration (Sec)</label>
                <input
                  type="number"
                  min="2"
                  max="15"
                  value={duration}
                  onChange={(e) => setDuration(parseInt(e.target.value, 10))}
                  className="w-full bg-edge-850 border border-edge-700 text-slate-200 rounded px-2.5 py-1.5 focus:outline-none"
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="text-slate-400 block mb-1">Delay ({simulatedDelay} ms)</label>
                <input
                  type="range"
                  min="0"
                  max="150"
                  step="5"
                  value={simulatedDelay}
                  onChange={(e) => setSimulatedDelay(parseInt(e.target.value, 10))}
                  className="w-full h-1 bg-edge-800 rounded accent-sky-400"
                />
              </div>
              <div>
                <label className="text-slate-400 block mb-1">Loss ({simulatedLoss}%)</label>
                <input
                  type="range"
                  min="0"
                  max="20"
                  step="1"
                  value={simulatedLoss}
                  onChange={(e) => setSimulatedLoss(parseInt(e.target.value, 10))}
                  className="w-full h-1 bg-edge-800 rounded accent-rose-400"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={isRunning}
              className="w-full py-2.5 mt-2 rounded bg-sky-500 hover:bg-sky-400 disabled:opacity-50 text-edge-950 font-bold text-xs uppercase tracking-wider transition-all flex items-center justify-center gap-2 shadow-lg shadow-sky-500/20"
            >
              <Play className="w-4 h-4" />
              {isRunning ? 'Running Dual Benchmark...' : 'Run Comparative Benchmark'}
            </button>
          </form>
        </div>

        {/* Experiment Results Table */}
        <div className="edge-panel p-5 lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-edge-800">
            <div>
              <h3 className="text-sm font-bold text-white font-mono uppercase tracking-wider">
                Benchmark Experiment History
              </h3>
              <p className="text-xs text-slate-400 mt-0.5">
                Saved empirical comparative runs showing measured bytes and data reduction %.
              </p>
            </div>
            <button
              onClick={handleDownloadCsv}
              className="px-3 py-1.5 rounded bg-edge-850 hover:bg-edge-800 text-slate-200 border border-edge-700 text-xs font-mono flex items-center gap-1.5 transition-colors"
            >
              <Download className="w-3.5 h-3.5 text-teal-400" /> Export CSV
            </button>
          </div>

          <div className="overflow-x-auto max-h-[380px]">
            <table className="w-full text-left text-xs font-mono">
              <thead className="bg-edge-850 text-slate-400 uppercase text-[10px] sticky top-0 border-b border-edge-800">
                <tr>
                  <th className="py-2.5 px-3">Run Name / ID</th>
                  <th className="py-2.5 px-3">Protocol</th>
                  <th className="py-2.5 px-3">Traditional (KB)</th>
                  <th className="py-2.5 px-3">Goal Wire (KB)</th>
                  <th className="py-2.5 px-3 text-teal-400 font-bold">Reduction %</th>
                  <th className="py-2.5 px-3">Trad Latency</th>
                  <th className="py-2.5 px-3">Goal Latency</th>
                  <th className="py-2.5 px-3">Date</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-edge-800">
                {history.length > 0 ? (
                  history.map((exp) => (
                    <tr key={exp.id} className="hover:bg-edge-850/50 transition-colors">
                      <td className="py-2.5 px-3 font-semibold text-white">
                        <div>{exp.name}</div>
                        <div className="text-[10px] text-slate-500 font-normal">{exp.experiment_id}</div>
                      </td>
                      <td className="py-2.5 px-3 text-slate-300">
                        <span className="px-1.5 py-0.5 rounded bg-sky-500/10 text-sky-400 border border-sky-500/20 text-[10px]">
                          {exp.protocol}
                        </span>
                      </td>
                      <td className="py-2.5 px-3 text-amber-400">
                        {(exp.traditional_bytes / 1024).toFixed(1)}
                      </td>
                      <td className="py-2.5 px-3 text-slate-200">
                        {(exp.goal_oriented_bytes / 1024).toFixed(2)}
                      </td>
                      <td className="py-2.5 px-3 text-teal-400 font-bold">
                        {exp.data_reduction_pct}%
                      </td>
                      <td className="py-2.5 px-3 text-slate-400">
                        {exp.traditional_latency_ms} ms
                      </td>
                      <td className="py-2.5 px-3 text-sky-400">
                        {exp.goal_latency_ms} ms
                      </td>
                      <td className="py-2.5 px-3 text-slate-500 text-[10px]">
                        {new Date(exp.created_at).toLocaleTimeString()}
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={8} className="text-center py-6 text-slate-500">
                      No experiments saved yet. Launch a benchmark to populate.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};
