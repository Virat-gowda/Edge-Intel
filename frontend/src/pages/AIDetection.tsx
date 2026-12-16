import React, { useState, useEffect } from 'react';
import { api, DetectionConfig } from '../services/api';
import { useApp } from '../context/AppContext';
import {
  Cpu,
  Upload,
  Sliders,
  CheckCircle2,
  XCircle,
  ShieldAlert,
  Layers,
  Settings2,
  FileVideo,
  RefreshCw,
} from 'lucide-react';

export const AIDetection: React.FC = () => {
  const { showToast, refreshOverview } = useApp();
  const [config, setConfig] = useState<DetectionConfig | null>(null);
  const [selectedGoal, setSelectedGoal] = useState<string>('restricted_zone');
  const [confidence, setConfidence] = useState<number>(0.45);
  const [selectedAdapter, setSelectedAdapter] = useState<string>('yolo');
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState<boolean>(false);
  const [roiCoordinates, setRoiCoordinates] = useState<string>('350, 150, 580, 380');

  const fetchConfig = async () => {
    try {
      const data = await api.getDetectionConfig();
      setConfig(data);
      setSelectedGoal(data.active_goal);
      setConfidence(data.confidence_threshold);
      setSelectedAdapter(data.active_model_adapter);
      if (data.custom_roi) {
        setRoiCoordinates(data.custom_roi.join(', '));
      }
    } catch (e) {}
  };

  useEffect(() => {
    fetchConfig();
  }, []);

  const handleSaveGoal = async () => {
    try {
      let parsedRoi: number[] | undefined = undefined;
      if (roiCoordinates.trim()) {
        parsedRoi = roiCoordinates.split(',').map((s) => parseInt(s.trim(), 10));
      }
      await api.setDetectionGoal(selectedGoal, confidence, parsedRoi);
      showToast(`Goal updated to ${selectedGoal.toUpperCase()} with confidence ${confidence}`);
      fetchConfig();
      refreshOverview();
    } catch (err: any) {
      showToast('Failed to update goal');
    }
  };

  const handleSwitchModel = async (adapterName: string) => {
    try {
      await api.switchModelAdapter(adapterName);
      setSelectedAdapter(adapterName);
      showToast(`Model adapter switched to ${adapterName}`);
      fetchConfig();
    } catch (e) {
      showToast('Could not switch model adapter');
    }
  };

  const handleFileUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadFile) return;
    setIsUploading(true);
    try {
      await api.uploadVideo(uploadFile);
      showToast(`Video ${uploadFile.name} uploaded and loaded!`);
      setUploadFile(null);
    } catch (err: any) {
      showToast(err.message || 'Upload failed');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Configuration & Policy Panel */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Goal Policy Config */}
        <div className="edge-panel p-5 lg:col-span-2 space-y-5">
          <div className="flex items-center justify-between pb-3 border-b border-edge-800">
            <div>
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <Sliders className="w-5 h-5 text-sky-400" /> Goal-Oriented Semantic Policy
              </h3>
              <p className="text-xs text-slate-400 mt-1">
                Configure task-specific rules that evaluate which objects are relevant to transmit.
              </p>
            </div>
            <button
              onClick={handleSaveGoal}
              className="px-4 py-2 bg-sky-500 hover:bg-sky-400 text-edge-950 font-semibold text-xs rounded transition-all shadow-md"
            >
              Apply Policy
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Goal Preset Select */}
            <div>
              <label className="block text-xs font-mono uppercase text-slate-400 mb-1.5">
                Target Application Goal
              </label>
              <select
                value={selectedGoal}
                onChange={(e) => setSelectedGoal(e.target.value)}
                className="w-full bg-edge-850 border border-edge-700 text-slate-200 text-xs rounded px-3 py-2 font-mono focus:outline-none focus:border-sky-500"
              >
                {config &&
                  Object.entries(config.supported_goals).map(([key, item]) => (
                    <option key={key} value={key}>
                      {item.name}
                    </option>
                  ))}
              </select>
              <p className="text-[11px] text-slate-400 mt-1 font-mono">
                {config?.supported_goals[selectedGoal]?.description}
              </p>
            </div>

            {/* Confidence Slider */}
            <div>
              <div className="flex justify-between items-center mb-1.5">
                <label className="text-xs font-mono uppercase text-slate-400">
                  Confidence Threshold
                </label>
                <span className="text-xs font-mono font-bold text-teal-400">
                  {(confidence * 100).toFixed(0)}%
                </span>
              </div>
              <input
                type="range"
                min="0.10"
                max="0.95"
                step="0.05"
                value={confidence}
                onChange={(e) => setConfidence(parseFloat(e.target.value))}
                className="w-full h-1.5 bg-edge-800 rounded-lg appearance-none cursor-pointer accent-teal-400"
              />
              <p className="text-[11px] text-slate-500 mt-1">
                Detections below {(confidence * 100).toFixed(0)}% are rejected to save network payload.
              </p>
            </div>

            {/* Region of Interest Coordinates */}
            <div>
              <label className="block text-xs font-mono uppercase text-slate-400 mb-1.5">
                Restricted ROI Box [x1, y1, x2, y2]
              </label>
              <input
                type="text"
                value={roiCoordinates}
                onChange={(e) => setRoiCoordinates(e.target.value)}
                placeholder="350, 150, 580, 380"
                className="w-full bg-edge-850 border border-edge-700 text-slate-200 text-xs rounded px-3 py-2 font-mono focus:outline-none focus:border-sky-500"
              />
              <p className="text-[11px] text-slate-500 mt-1">
                Pixel boundaries for restricted security zone filtering.
              </p>
            </div>

            {/* Target Classes Allowed */}
            <div>
              <label className="block text-xs font-mono uppercase text-slate-400 mb-1.5">
                Goal Allowed Classes
              </label>
              <div className="flex flex-wrap gap-1.5 mt-1">
                {config?.supported_goals[selectedGoal]?.classes.map((c) => (
                  <span
                    key={c}
                    className="px-2 py-0.5 rounded text-[11px] font-mono bg-sky-500/10 text-sky-300 border border-sky-500/30 uppercase"
                  >
                    {c}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Model Adapter Architecture */}
        <div className="edge-panel p-5 space-y-4">
          <div className="pb-3 border-b border-edge-800">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider font-mono">
              Interchangeable Model Adapter
            </h3>
            <p className="text-xs text-slate-400 mt-1">
              Hot-swap detection backends without stopping communication.
            </p>
          </div>

          <div className="space-y-3">
            <div
              onClick={() => handleSwitchModel('yolo')}
              className={`p-3 rounded-md border cursor-pointer transition-all ${
                selectedAdapter === 'yolo'
                  ? 'bg-sky-500/15 border-sky-500/50 shadow-sm'
                  : 'bg-edge-850 border-edge-800 hover:border-slate-700'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white font-mono">YOLOv8 Ultralytics</span>
                {selectedAdapter === 'yolo' && (
                  <span className="text-[10px] font-mono text-sky-400 font-semibold">ACTIVE</span>
                )}
              </div>
              <p className="text-[11px] text-slate-400 mt-1">
                Deep neural network pretrained on COCO (80 classes).
              </p>
            </div>

            <div
              onClick={() => handleSwitchModel('cv_contour')}
              className={`p-3 rounded-md border cursor-pointer transition-all ${
                selectedAdapter === 'cv_contour'
                  ? 'bg-sky-500/15 border-sky-500/50 shadow-sm'
                  : 'bg-edge-850 border-edge-800 hover:border-slate-700'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white font-mono">OpenCV CV-Contour Adapter</span>
                {selectedAdapter === 'cv_contour' && (
                  <span className="text-[10px] font-mono text-sky-400 font-semibold">ACTIVE</span>
                )}
              </div>
              <p className="text-[11px] text-slate-400 mt-1">
                Zero-weight deterministic fallback for low-power IoT chips.
              </p>
            </div>
          </div>

          {/* Upload Video File */}
          <div className="pt-3 border-t border-edge-800">
            <div className="text-xs font-mono uppercase text-slate-400 mb-2">Upload Test Video</div>
            <form onSubmit={handleFileUpload} className="space-y-2">
              <input
                type="file"
                accept=".mp4,.avi,.mov"
                onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
                className="w-full text-xs text-slate-400 file:mr-2 file:py-1.5 file:px-3 file:rounded file:border-0 file:text-xs file:font-semibold file:bg-edge-800 file:text-slate-200 hover:file:bg-edge-700 cursor-pointer"
              />
              <button
                type="submit"
                disabled={!uploadFile || isUploading}
                className="w-full py-1.5 bg-edge-800 hover:bg-edge-700 disabled:opacity-50 text-slate-200 text-xs font-mono rounded transition-colors flex items-center justify-center gap-2"
              >
                <Upload className="w-3.5 h-3.5 text-sky-400" />
                {isUploading ? 'Uploading...' : 'Load Video into Engine'}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
};
