import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import { useApp } from '../context/AppContext';
import {
  Radio,
  Send,
  Download,
  Lock,
  Layers,
  Code2,
  CheckCircle2,
  AlertTriangle,
  Play,
  Square,
  ShieldCheck,
} from 'lucide-react';

export const CommunicationEngine: React.FC = () => {
  const { overview, refreshOverview, showToast } = useApp();
  const [mode, setMode] = useState<string>('goal_oriented');
  const [protocol, setProtocol] = useState<string>('TCP');
  const [encryption, setEncryption] = useState<boolean>(true);
  const [simulatedDelay, setSimulatedDelay] = useState<number>(0);
  const [simulatedLoss, setSimulatedLoss] = useState<number>(0);
  const [isTransmitting, setIsTransmitting] = useState<boolean>(false);
  const [payloadSample, setPayloadSample] = useState<string>('');

  useEffect(() => {
    if (overview) {
      setMode(overview.current_mode);
      setProtocol(overview.current_protocol);
      setIsTransmitting(overview.is_transmitting);
    }
  }, [overview]);

  useEffect(() => {
    if (mode === 'goal_oriented') {
      const sample = {
        session_id: 'SESS-2026-ALPHA',
        camera_id: 'CAM-001',
        frame_index: 1042,
        timestamp: new Date().toISOString(),
        goal: 'restricted_zone',
        detections: [
          {
            object: 'car',
            confidence: 0.94,
            position: { x: 380, y: 190, width: 95, height: 50 },
            decision: 'TRANSMIT',
            decision_reason: "High-priority alert: 'car' inside restricted zone",
          },
        ],
        signature: 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
      };
      setPayloadSample(JSON.stringify(sample, null, 2));
    } else {
      setPayloadSample(
        `// MODE 1: Traditional Raw Compressed Video Frame\n` +
        `[JPEG BINARY FRAME BUFFER]\n` +
        `Magic: 0xFFD8FFE0 (JFIF)\n` +
        `Resolution: 640 x 480 @ 80% Quality\n` +
        `Total Wire Bytes: ~36,840 Bytes\n` +
        `Header: [4-byte Len: 36840][Mode: 1][HMAC-SHA256: 32 bytes]\n` +
        `Payload: <Binary Image Raw Stream...>`
      );
    }
  }, [mode]);

  const handleToggleTransmit = async () => {
    if (isTransmitting) {
      await api.stopCommunication();
      setIsTransmitting(false);
      showToast('Transmission stopped');
    } else {
      await api.startCommunication({
        mode,
        protocol,
        camera_id: 'CAM-001',
        target_goal: 'restricted_zone',
        encryption,
        simulated_delay_ms: simulatedDelay,
        simulated_packet_loss_pct: simulatedLoss,
      });
      setIsTransmitting(true);
      showToast(`Transmission started in ${mode.toUpperCase()} mode via ${protocol}`);
    }
    refreshOverview();
  };

  return (
    <div className="space-y-6">
      {/* Top Banner Control */}
      <div className="edge-panel p-5 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <Radio className="w-5 h-5 text-teal-400" /> Real Socket Communication Pipeline
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Toggle between Traditional Full-Frame Transmission and Goal-Oriented Semantic Transmission over actual network sockets.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleToggleTransmit}
            className={`px-5 py-2.5 rounded-md text-xs font-semibold flex items-center gap-2 transition-all shadow-lg ${
              isTransmitting
                ? 'bg-rose-500 hover:bg-rose-400 text-white shadow-rose-500/20'
                : 'bg-teal-500 hover:bg-teal-400 text-edge-950 shadow-teal-500/20'
            }`}
          >
            {isTransmitting ? <Square className="w-4 h-4" /> : <Play className="w-4 h-4" />}
            {isTransmitting ? 'Stop Live Transmission' : 'Start Live Transmission'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Transmission Settings Form */}
        <div className="edge-panel p-5 space-y-4">
          <h3 className="text-sm font-bold text-white font-mono uppercase tracking-wider pb-3 border-b border-edge-800">
            Pipeline Configuration
          </h3>

          {/* Mode Selection */}
          <div>
            <label className="block text-xs font-mono uppercase text-slate-400 mb-1.5">
              Communication Mode
            </label>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => setMode('goal_oriented')}
                className={`py-2 px-3 rounded text-xs font-mono font-semibold transition-all border ${
                  mode === 'goal_oriented'
                    ? 'bg-teal-500/15 border-teal-500 text-teal-300'
                    : 'bg-edge-850 border-edge-800 text-slate-400'
                }`}
              >
                Goal-Oriented (Mode 2)
              </button>
              <button
                type="button"
                onClick={() => setMode('traditional')}
                className={`py-2 px-3 rounded text-xs font-mono font-semibold transition-all border ${
                  mode === 'traditional'
                    ? 'bg-amber-500/15 border-amber-500 text-amber-300'
                    : 'bg-edge-850 border-edge-800 text-slate-400'
                }`}
              >
                Traditional (Mode 1)
              </button>
            </div>
          </div>

          {/* Protocol Selection */}
          <div>
            <label className="block text-xs font-mono uppercase text-slate-400 mb-1.5">
              Transport Protocol
            </label>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => setProtocol('TCP')}
                className={`py-2 px-3 rounded text-xs font-mono font-semibold border ${
                  protocol === 'TCP'
                    ? 'bg-sky-500/15 border-sky-500 text-sky-300'
                    : 'bg-edge-850 border-edge-800 text-slate-400'
                }`}
              >
                TCP (Port 9001)
              </button>
              <button
                type="button"
                onClick={() => setProtocol('UDP')}
                className={`py-2 px-3 rounded text-xs font-mono font-semibold border ${
                  protocol === 'UDP'
                    ? 'bg-sky-500/15 border-sky-500 text-sky-300'
                    : 'bg-edge-850 border-edge-800 text-slate-400'
                }`}
              >
                UDP (Port 9002)
              </button>
            </div>
          </div>

          {/* Encryption Toggle */}
          <div className="pt-2 border-t border-edge-800">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={encryption}
                onChange={(e) => setEncryption(e.target.checked)}
                className="rounded bg-edge-800 border-edge-700 text-sky-500 focus:ring-0"
              />
              <span className="text-xs font-mono text-slate-300 flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                Enable Authenticated Encryption
              </span>
            </label>
            <div className="text-[11px] text-slate-500 mt-1 pl-6">
              {protocol === 'TCP' ? 'TLS 1.3 socket negotiation' : 'AES-256-GCM authenticated cipher'}
            </div>
          </div>

          {/* Simulated Delay */}
          <div className="pt-2 border-t border-edge-800">
            <div className="flex justify-between text-xs font-mono text-slate-400 mb-1">
              <span>Simulated Network Latency</span>
              <span className="text-slate-200">{simulatedDelay} ms</span>
            </div>
            <input
              type="range"
              min="0"
              max="200"
              step="5"
              value={simulatedDelay}
              onChange={(e) => setSimulatedDelay(parseInt(e.target.value, 10))}
              className="w-full h-1.5 bg-edge-800 rounded appearance-none accent-sky-400"
            />
          </div>

          {/* Simulated Loss */}
          <div>
            <div className="flex justify-between text-xs font-mono text-slate-400 mb-1">
              <span>Simulated Packet Loss</span>
              <span className="text-slate-200">{simulatedLoss}%</span>
            </div>
            <input
              type="range"
              min="0"
              max="30"
              step="1"
              value={simulatedLoss}
              onChange={(e) => setSimulatedLoss(parseInt(e.target.value, 10))}
              className="w-full h-1.5 bg-edge-800 rounded appearance-none accent-rose-400"
            />
          </div>
        </div>

        {/* Payload Inspector & Socket Telemetry */}
        <div className="edge-panel p-5 lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-edge-800">
            <div>
              <h3 className="text-sm font-bold text-white font-mono uppercase tracking-wider flex items-center gap-2">
                <Code2 className="w-4 h-4 text-sky-400" /> Wire Payload Inspection
              </h3>
              <p className="text-xs text-slate-400 mt-0.5">
                Inspect structured message serialization versus raw frame overhead.
              </p>
            </div>
            <div className="text-xs font-mono text-teal-400 bg-teal-500/10 px-2 py-0.5 rounded border border-teal-500/20">
              {mode === 'goal_oriented' ? 'JSON / 420 Bytes' : 'JPEG / 36,840 Bytes'}
            </div>
          </div>

          <div className="bg-edge-950 p-4 rounded-md border border-edge-800 font-mono text-xs text-slate-300 max-h-72 overflow-y-auto">
            <pre>{payloadSample}</pre>
          </div>

          {/* Live Socket Status Cards */}
          <div className="grid grid-cols-3 gap-3 pt-2 text-xs font-mono">
            <div className="p-3 rounded bg-edge-850 border border-edge-800">
              <div className="text-slate-500">Packets Sent</div>
              <div className="text-base font-bold text-white mt-1">
                {overview?.messages_transmitted ?? 0}
              </div>
            </div>

            <div className="p-3 rounded bg-edge-850 border border-edge-800">
              <div className="text-slate-500">Traditional Transmitted</div>
              <div className="text-base font-bold text-amber-400 mt-1">
                {((overview?.traditional_bytes ?? 0) / 1024).toFixed(1)} KB
              </div>
            </div>

            <div className="p-3 rounded bg-edge-850 border border-edge-800">
              <div className="text-slate-500">Goal-Oriented Wire</div>
              <div className="text-base font-bold text-teal-400 mt-1">
                {((overview?.goal_bytes ?? 0) / 1024).toFixed(2)} KB
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
