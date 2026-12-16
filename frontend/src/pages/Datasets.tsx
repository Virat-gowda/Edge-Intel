import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import {
  Database, Play, RefreshCw, CheckCircle2, AlertCircle,
  Video, Layers, ChevronRight,
} from 'lucide-react';
import { DOMAIN_DATASETS, colorMap, badgeColorMap } from '../constants/datasets';

export const Datasets: React.FC = () => {
  const { showToast, setActiveTab } = useApp();
  const [datasets, setDatasets] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [activeDataset, setActiveDataset] = useState<string | null>(null);

  const fetchDatasets = async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/video/datasets');
      const data = await res.json();
      setDatasets(data.datasets || []);
    } catch (e) {
      setDatasets([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchDatasets(); }, []);

  const getDatasetInfo = (profileId: string) =>
    datasets.find(d => d.profile_id === profileId);

  const handleLoadDataset = async (domain: typeof DOMAIN_DATASETS[0]) => {
    setActiveDataset(domain.profile_id);
    try {
      // Load the video file
      await api.controlVideo('set_source', `sample_data/${domain.file}`);
      // Activate the matching profile
      await fetch('/api/profiles/activate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ profile_id: domain.profile_id }),
      });
      showToast(`✓ Loaded: ${domain.icon} ${domain.label}`);
      // Navigate to live monitoring
      setTimeout(() => setActiveTab('live'), 800);
    } catch (e) {
      showToast('Failed to load dataset');
      setActiveDataset(null);
    }
  };

  const handleGenerateAll = async () => {
    setGenerating(true);
    showToast('Generating all 7 domain datasets...');
    try {
      const res = await fetch('/api/video/datasets/generate', { method: 'POST' });
      const data = await res.json();
      const ready = data.generated?.filter((d: any) => d.status === 'ready').length || 0;
      await fetchDatasets();
      showToast(`✓ Generated ${ready}/7 datasets`);
    } catch (e) {
      showToast('Dataset generation failed');
    } finally {
      setGenerating(false);
    }
  };

  const totalReady = DOMAIN_DATASETS.filter(d => {
    const info = getDatasetInfo(d.profile_id);
    return info?.ready;
  }).length;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="edge-panel p-5 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-sky-400 font-mono text-xs uppercase tracking-wider font-semibold">
            <Database className="w-4 h-4" />
            Domain Dataset Registry
          </div>
          <h2 className="text-xl font-bold text-white mt-1">
            7 Application Domain Datasets
          </h2>
          <p className="text-sm text-slate-400 mt-1">
            Synthetic video datasets generated deterministically for each application profile.
            Select any dataset to load it and switch to Live Monitoring.
          </p>
        </div>

        <div className="flex items-center gap-3 shrink-0">
          <div className="text-center">
            <div className="text-2xl font-bold font-mono text-teal-400">{totalReady}/7</div>
            <div className="text-xs text-slate-500">Datasets Ready</div>
          </div>

          <button
            onClick={handleGenerateAll}
            disabled={generating}
            className="flex items-center gap-2 px-4 py-2 rounded-md bg-sky-500 hover:bg-sky-400 disabled:opacity-50 text-black font-semibold text-xs transition-all"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${generating ? 'animate-spin' : ''}`} />
            {generating ? 'Generating...' : 'Regenerate All'}
          </button>

          <button
            onClick={fetchDatasets}
            className="p-2 rounded-md bg-edge-850 border border-edge-700 text-slate-400 hover:text-slate-200 transition-colors"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Dataset Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {DOMAIN_DATASETS.map((domain) => {
          const info = getDatasetInfo(domain.profile_id);
          const isReady = info?.ready ?? false;
          const sizeKb = info?.size_kb ?? 0;
          const isActive = activeDataset === domain.profile_id;

          return (
            <div
              key={domain.profile_id}
              className={`edge-panel p-5 border transition-all ${colorMap[domain.color]} ${isActive ? 'ring-1 ring-sky-500/50' : ''}`}
            >
              {/* Card header */}
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-3">
                  <span className="text-2xl">{domain.icon}</span>
                  <div>
                    <h3 className="text-sm font-bold text-white">{domain.label}</h3>
                    <div className="flex items-center gap-1.5 mt-0.5">
                      {isReady ? (
                        <span className="flex items-center gap-1 text-[10px] font-mono text-emerald-400">
                          <CheckCircle2 className="w-3 h-3" /> READY · {sizeKb} KB
                        </span>
                      ) : (
                        <span className="flex items-center gap-1 text-[10px] font-mono text-rose-400">
                          <AlertCircle className="w-3 h-3" /> NOT GENERATED
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              </div>

              {/* Description */}
              <p className="text-xs text-slate-400 leading-relaxed mb-4">
                {domain.description}
              </p>

              {/* Objects detected */}
              <div className="mb-4">
                <div className="text-[10px] font-mono text-slate-500 uppercase tracking-wider mb-1.5">
                  YOLO Objects
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {domain.objects.map(obj => (
                    <span
                      key={obj}
                      className={`px-2 py-0.5 rounded text-[10px] font-mono border ${badgeColorMap[domain.color]}`}
                    >
                      {obj}
                    </span>
                  ))}
                </div>
              </div>

              {/* Goal + file info */}
              <div className="flex items-center justify-between text-[10px] font-mono text-slate-500 mb-4 pb-3 border-b border-edge-800">
                <span>Goal: <span className="text-slate-300">{domain.goal}</span></span>
                <span className="font-mono text-slate-500">{domain.file}</span>
              </div>

              {/* Action buttons */}
              <div className="flex gap-2">
                <button
                  onClick={() => handleLoadDataset(domain)}
                  disabled={!isReady || isActive}
                  className={`flex-1 flex items-center justify-center gap-2 py-2 rounded-md text-xs font-semibold transition-all ${
                    isActive
                      ? 'bg-teal-500/20 text-teal-300 border border-teal-500/40 cursor-default'
                      : isReady
                      ? 'bg-sky-500 hover:bg-sky-400 text-black'
                      : 'bg-edge-850 text-slate-500 cursor-not-allowed border border-edge-800'
                  }`}
                >
                  {isActive ? (
                    <><CheckCircle2 className="w-3.5 h-3.5" /> Active</>
                  ) : (
                    <><Play className="w-3.5 h-3.5" /> Load & Play</>
                  )}
                </button>

                <button
                  onClick={() => setActiveTab('live')}
                  title="Open Live Monitoring"
                  className="p-2 rounded-md bg-edge-850 border border-edge-700 text-slate-400 hover:text-sky-400 hover:border-sky-500/40 transition-colors"
                >
                  <Video className="w-3.5 h-3.5" />
                </button>

                <button
                  onClick={() => setActiveTab('profiles')}
                  title="View Application Profile"
                  className="p-2 rounded-md bg-edge-850 border border-edge-700 text-slate-400 hover:text-teal-400 hover:border-teal-500/40 transition-colors"
                >
                  <Layers className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {/* How to use */}
      <div className="edge-panel p-5">
        <h3 className="text-sm font-bold text-white mb-3 flex items-center gap-2">
          <ChevronRight className="w-4 h-4 text-sky-400" />
          How to Use Datasets
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs text-slate-400">
          <div className="space-y-1">
            <div className="text-sky-400 font-semibold font-mono">1. LOAD DATASET</div>
            <p>Click "Load &amp; Play" on any domain card. This sets the video source and activates the matching Application Profile automatically.</p>
          </div>
          <div className="space-y-1">
            <div className="text-teal-400 font-semibold font-mono">2. START MONITORING</div>
            <p>Navigate to <strong className="text-slate-300">Live Monitoring</strong> and click "Start Network Transmit". The AI will detect objects and transmit goal-oriented messages.</p>
          </div>
          <div className="space-y-1">
            <div className="text-emerald-400 font-semibold font-mono">3. VIEW RESULTS</div>
            <p>Go to the domain-specific page (Industrial Intelligence, Robotics, etc.) to see detections, pose data, inspection results, and robot tasks in real time.</p>
          </div>
        </div>
      </div>
    </div>
  );
};
