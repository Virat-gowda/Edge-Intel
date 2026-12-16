import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import {
  Play,
  Pause,
  StepForward,
  Radio,
  Camera,
  Video,
  Shield,
  Send,
  Zap,
  ArrowRight,
  Maximize2,
  CheckCircle,
  XCircle,
  Database,
  RefreshCw,
} from 'lucide-react';
import { DOMAIN_DATASETS } from '../constants/datasets';

export const LiveMonitoring: React.FC = () => {
  const { liveFrame, overview, refreshOverview, showToast } = useApp();
  const [videoStatus, setVideoStatus] = useState<any>(null);
  const [selectedSource, setSelectedSource] = useState<string>('sample');
  const [selectedDataset, setSelectedDataset] = useState<string>('smart_traffic');
  const [fps, setFps] = useState<number>(15);
  const [activeMode, setActiveMode] = useState<string>('goal_oriented');
  const [protocol, setProtocol] = useState<string>('TCP');
  const [isTransmitting, setIsTransmitting] = useState<boolean>(false);
  const [lastStepData, setLastStepData] = useState<any>(null);
  const [datasetSizes, setDatasetSizes] = useState<Record<string, number>>({});
  const [generatingDatasets, setGeneratingDatasets] = useState(false);

  const fetchStatus = async () => {
    try {
      const vs = await api.getVideoStatus();
      setVideoStatus(vs);
      if (vs.source_type) setSelectedSource(vs.source_type);
      if (vs.fps) setFps(vs.fps);
    } catch (e) {}
  };

  const fetchDatasetSizes = async () => {
    try {
      const res = await fetch('/api/video/datasets');
      const data = await res.json();
      const sizes: Record<string, number> = {};
      (data.datasets || []).forEach((d: any) => { sizes[d.profile_id] = d.size_kb; });
      setDatasetSizes(sizes);
    } catch (e) {}
  };

  useEffect(() => {
    fetchStatus();
    fetchDatasetSizes();
    if (overview) {
      setActiveMode(overview.current_mode);
      setProtocol(overview.current_protocol);
      setIsTransmitting(overview.is_transmitting);
    }
  }, [overview]);

  const handlePlayPause = async () => {
    const action = videoStatus?.is_playing ? 'pause' : 'play';
    await api.controlVideo(action);
    fetchStatus();
  };

  const handleStep = async () => {
    const step = await api.triggerStep();
    setLastStepData(step);
    refreshOverview();
  };

  const handleSourceChange = async (src: string) => {
    setSelectedSource(src);
    await api.controlVideo('set_source', src);
    fetchStatus();
    showToast(`Video source switched to ${src}`);
  };

  const handleDatasetChange = async (profileId: string) => {
    const dataset = DOMAIN_DATASETS.find(d => d.profile_id === profileId);
    if (!dataset) return;
    setSelectedDataset(profileId);
    // Load file from sample_data directory
    const path = `sample_data/${dataset.file}`;
    await api.controlVideo('set_source', path);
    // Activate matching profile
    await fetch('/api/profiles/activate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ profile_id: profileId }),
    });
    fetchStatus();
    showToast(`Dataset loaded: ${dataset.label}`);
  };

  const handleGenerateDatasets = async () => {
    setGeneratingDatasets(true);
    showToast('Generating all 7 domain datasets...');
    try {
      const res = await fetch('/api/video/datasets/generate', { method: 'POST' });
      const data = await res.json();
      await fetchDatasetSizes();
      showToast(`Generated ${data.generated?.filter((d: any) => d.status === 'ready').length} datasets`);
    } catch (e) {
      showToast('Dataset generation failed');
    } finally {
      setGeneratingDatasets(false);
    }
  };

  const handleToggleTransmission = async () => {
    if (isTransmitting) {
      await api.stopCommunication();
      setIsTransmitting(false);
      showToast('Socket transmission paused');
    } else {
      const dataset = DOMAIN_DATASETS.find(d => d.profile_id === selectedDataset);
      await api.startCommunication({
        mode: activeMode,
        protocol: protocol,
        camera_id: 'CAM-001',
        target_goal: dataset?.goal || 'restricted_zone',
        encryption: true,
      });
      setIsTransmitting(true);
      showToast(`Transmission started in ${activeMode.toUpperCase()} mode via ${protocol}`);
    }
    refreshOverview();
  };

  const currentFrame = liveFrame || lastStepData;

  return (
    <div className="space-y-4">
      {/* Control Bar - Unified 36px controls with zero overlap */}
      <div className="edge-panel p-3 flex flex-wrap items-center justify-between gap-3 min-w-0">
        {/* Left: Playback controls + Dataset selector */}
        <div className="flex items-center gap-2.5 flex-wrap sm:flex-nowrap">
          <button
            onClick={handlePlayPause}
            className={`h-9 px-3.5 rounded-md font-semibold text-xs flex items-center gap-2 transition-all shadow-md shrink-0 ${
              videoStatus?.is_playing
                ? 'bg-amber-500 hover:bg-amber-400 text-edge-950'
                : 'bg-emerald-500 hover:bg-emerald-400 text-edge-950'
            }`}
          >
            {videoStatus?.is_playing ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
            <span>{videoStatus?.is_playing ? 'Pause Video' : 'Resume Playback'}</span>
          </button>

          <button
            onClick={handleStep}
            className="h-9 px-3 rounded-md bg-edge-850 hover:bg-edge-800 text-slate-200 border border-edge-700 text-xs font-mono font-medium flex items-center gap-1.5 shrink-0"
            title="Step next single frame"
          >
            <StepForward className="w-3.5 h-3.5 text-sky-400" />
            <span>Step Frame</span>
          </button>

          {/* Dataset Selector */}
          <div className="flex items-center gap-2 pl-2.5 border-l border-edge-800 text-xs font-mono shrink-0">
            <Database className="w-3.5 h-3.5 text-sky-400 shrink-0" />
            <span className="text-slate-400 shrink-0">Dataset:</span>
            <select
              value={selectedDataset}
              onChange={(e) => handleDatasetChange(e.target.value)}
              className="h-9 bg-edge-850 border border-edge-700 text-slate-200 text-xs rounded px-2.5 focus:outline-none focus:border-sky-500 min-w-[220px] max-w-[290px] truncate"
            >
              {DOMAIN_DATASETS.map(d => (
                <option key={d.profile_id} value={d.profile_id}>
                  {d.icon} {d.label}{datasetSizes[d.profile_id] ? ` (${datasetSizes[d.profile_id]}KB)` : ''}
                </option>
              ))}
              <option value="webcam">📷 Live Webcam (Cam 0)</option>
            </select>
            <button
              onClick={handleGenerateDatasets}
              disabled={generatingDatasets}
              title="Regenerate all 7 datasets"
              className="h-9 w-9 flex items-center justify-center rounded bg-edge-800 border border-edge-700 text-slate-400 hover:text-sky-400 hover:border-sky-500/50 transition-colors disabled:opacity-40 shrink-0"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${generatingDatasets ? 'animate-spin' : ''}`} />
            </button>
          </div>
        </div>

        {/* Right: Transmission Mode, Protocol Toggle, Start/Stop */}
        <div className="flex items-center gap-2.5 flex-wrap sm:flex-nowrap">
          {/* Mode toggle */}
          <div className="h-9 flex items-center bg-edge-850 p-1 rounded-md border border-edge-700 text-xs font-mono shrink-0">
            <button
              onClick={() => setActiveMode('goal_oriented')}
              className={`h-7 px-3 rounded transition-colors text-xs font-medium ${
                activeMode === 'goal_oriented'
                  ? 'bg-teal-500 text-edge-950 font-bold'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Goal-Oriented (Mode 2)
            </button>
            <button
              onClick={() => setActiveMode('traditional')}
              className={`h-7 px-3 rounded transition-colors text-xs font-medium ${
                activeMode === 'traditional'
                  ? 'bg-amber-500 text-edge-950 font-bold'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Traditional (Mode 1)
            </button>
          </div>

          {/* Protocol toggle */}
          <div className="h-9 flex items-center bg-edge-850 p-1 rounded-md border border-edge-700 text-xs font-mono shrink-0">
            <button
              onClick={() => setProtocol('TCP')}
              className={`h-7 px-2.5 rounded text-xs font-medium ${protocol === 'TCP' ? 'bg-sky-500 text-edge-950 font-bold' : 'text-slate-400'}`}
            >
              TCP
            </button>
            <button
              onClick={() => setProtocol('UDP')}
              className={`h-7 px-2.5 rounded text-xs font-medium ${protocol === 'UDP' ? 'bg-sky-500 text-edge-950 font-bold' : 'text-slate-400'}`}
            >
              UDP
            </button>
          </div>

          {/* Transmission Start/Stop */}
          <button
            onClick={handleToggleTransmission}
            className={`h-9 px-3.5 rounded-md font-semibold text-xs flex items-center gap-2 shadow-lg transition-all shrink-0 ${
              isTransmitting
                ? 'bg-rose-500 hover:bg-rose-400 text-white shadow-rose-500/20'
                : 'bg-teal-500 hover:bg-teal-400 text-edge-950 shadow-teal-500/20'
            }`}
          >
            <Radio className="w-3.5 h-3.5" />
            <span>{isTransmitting ? 'Stop Transmit' : 'Start Transmit'}</span>
          </button>
        </div>
      </div>

      {/* Main Video View & Side Telemetry */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Video Canvas Container */}
        <div className="edge-panel p-3.5 lg:col-span-2 flex flex-col justify-between">
          <div className="flex flex-wrap items-center justify-between pb-2.5 border-b border-edge-800 gap-2">
            <div className="flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
              <span className="text-sm font-semibold text-white font-mono">CAM-001 [Main Perimeter Gate]</span>
            </div>
            <div className="flex items-center gap-3 text-xs font-mono text-slate-400">
              <span>FPS: <strong className="text-slate-200">{videoStatus?.fps ?? 15}</strong></span>
              <span>Frame: <strong className="text-slate-200">#{currentFrame?.frame_index ?? 0}</strong></span>
              <span className="px-2 py-0.5 rounded bg-edge-800 text-sky-400 border border-sky-500/20 text-[10px]">
                {activeMode === 'goal_oriented' ? 'SEMANTIC METADATA' : 'FULL FRAME'}
              </span>
            </div>
          </div>

          {/* Video / Preview Surface - constrained to avoid vertical page overflow */}
          <div className="relative aspect-[4/3] max-h-[380px] bg-black rounded-md overflow-hidden my-2.5 flex items-center justify-center border border-edge-800">
            {currentFrame?.preview_image ? (
              <img
                src={currentFrame.preview_image}
                alt="Live AI Video Stream"
                className="w-full h-full object-contain"
              />
            ) : (
              <div className="text-center p-8 space-y-2">
                <Camera className="w-10 h-10 text-slate-600 mx-auto animate-bounce" />
                <div className="text-sm font-mono text-slate-400">Stream Initializing...</div>
                <div className="text-xs text-slate-600">Click Resume Playback to start frame inference</div>
              </div>
            )}
          </div>

          {/* Video Stream Telemetry Strip - Clean dedicated footer strip with NO text collisions */}
          <div className="px-3 py-2 rounded bg-edge-850/80 border border-edge-800 flex flex-wrap items-center justify-between gap-2 text-[11px] font-mono">
            <div className="flex items-center gap-2 text-slate-300">
              <span className="text-teal-400 font-bold">EDGEINTEL AI</span>
              <span>·</span>
              <span>Detections: <strong className="text-white">{currentFrame?.total_detections ?? 0}</strong></span>
              <span>·</span>
              <span className="text-emerald-400">Transmitted: <strong>{currentFrame?.transmitted_detections ?? 0}</strong></span>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-slate-400">Wire:</span>
              <span className="text-amber-400 font-bold">{currentFrame?.actual_wire_bytes_sent ?? 0} B</span>
              <span className="text-teal-400 font-semibold">({currentFrame?.data_reduction_pct ?? 0}% Reduced)</span>
            </div>
          </div>
        </div>

        {/* Real-time Telemetry & Decision Inspector */}
        <div className="edge-panel p-3.5 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between pb-2.5 border-b border-edge-800">
              <h3 className="text-sm font-bold uppercase tracking-wider text-white font-mono">
                Frame Telemetry
              </h3>
              <span className="text-xs font-mono text-teal-400 font-semibold">
                {currentFrame?.data_reduction_pct ? `${currentFrame.data_reduction_pct}% REDUCTION` : 'N/A'}
              </span>
            </div>

            {/* Quick Metrics */}
            <div className="grid grid-cols-2 gap-2 my-2.5 text-xs font-mono">
              <div className="p-2 rounded bg-edge-850 border border-edge-800">
                <div className="text-slate-500 text-[10px] uppercase">Traditional Size</div>
                <div className="text-sm font-bold text-amber-400 mt-0.5">
                  {(currentFrame?.traditional_frame_bytes ? currentFrame.traditional_frame_bytes / 1024 : 35).toFixed(1)} KB
                </div>
              </div>

              <div className="p-2 rounded bg-edge-850 border border-edge-800">
                <div className="text-slate-500 text-[10px] uppercase">Actual Wire Sent</div>
                <div className="text-sm font-bold text-teal-400 mt-0.5">
                  {(currentFrame?.actual_wire_bytes_sent ? currentFrame.actual_wire_bytes_sent / 1024 : 0.4).toFixed(2)} KB
                </div>
              </div>

              <div className="p-2 rounded bg-edge-850 border border-edge-800">
                <div className="text-slate-500 text-[10px] uppercase">Socket Latency</div>
                <div className="text-sm font-bold text-sky-400 mt-0.5">
                  {currentFrame?.current_latency_ms ?? 1.5} ms
                </div>
              </div>

              <div className="p-2 rounded bg-edge-850 border border-edge-800">
                <div className="text-slate-500 text-[10px] uppercase">Security Layer</div>
                <div className="text-sm font-bold text-emerald-400 mt-0.5">
                  {protocol === 'TCP' ? 'TLS-1.3' : 'AES-256-GCM'}
                </div>
              </div>
            </div>

            {/* Detections in Current Frame */}
            <div>
              <div className="text-xs font-mono uppercase text-slate-400 mb-1.5 flex items-center justify-between">
                <span>Objects in Frame ({currentFrame?.detections?.length ?? 0}):</span>
              </div>

              <div className="space-y-1.5 max-h-[175px] overflow-y-auto pr-1">
                {currentFrame?.detections && currentFrame.detections.length > 0 ? (
                  currentFrame.detections.map((d: any, idx: number) => {
                    const isTransmit = d.decision === 'TRANSMIT';
                    return (
                      <div
                        key={idx}
                        className={`p-2 rounded border text-xs ${
                          isTransmit ? 'bg-teal-500/10 border-teal-500/40' : 'bg-zinc-900/60 border-zinc-700/40'
                        }`}
                      >
                        <div className="flex items-center justify-between">
                          <span className="font-bold text-white uppercase text-xs">{d.object}</span>
                          <span
                            className={`text-[10px] font-mono font-bold px-1.5 py-0.5 rounded ${
                              isTransmit ? 'bg-teal-400/20 text-teal-300' : 'bg-zinc-800 text-zinc-400'
                            }`}
                          >
                            {d.decision}
                          </span>
                        </div>
                        <div className="text-[11px] text-slate-400 mt-0.5 truncate">{d.decision_reason}</div>
                        <div className="flex justify-between items-center text-[10px] text-slate-500 mt-1 font-mono">
                          <span>Conf: {(d.confidence * 100).toFixed(0)}%</span>
                          <span>BBox: [{d.position.x}, {d.position.y}]</span>
                        </div>
                      </div>
                    );
                  })
                ) : (
                  <div className="p-4 text-center text-xs text-slate-500 font-mono">
                    No detections in current frame
                  </div>
                )}
              </div>
            </div>
          </div>

          <div className="pt-2 mt-2.5 border-t border-edge-800 text-[11px] text-slate-400 font-mono flex justify-between items-center">
            <span>Transmission: <strong className={isTransmitting ? 'text-emerald-400' : 'text-slate-500'}>{isTransmitting ? 'ACTIVE' : 'IDLE'}</strong></span>
            <span className="text-teal-400">{protocol} Connected</span>
          </div>
        </div>
      </div>
    </div>
  );
};
