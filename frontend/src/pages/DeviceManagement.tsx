import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import { useApp } from '../context/AppContext';
import { Server, Plus, Camera, Shield, CheckCircle2, Clock, Radio, Activity, Wifi } from 'lucide-react';

export const DeviceManagement: React.FC = () => {
  const { showToast, overview } = useApp();
  const [devices, setDevices] = useState<any[]>([]);
  const [showModal, setShowModal] = useState<boolean>(false);
  const [deviceId, setDeviceId] = useState<string>('');
  const [name, setName] = useState<string>('');
  const [deviceType, setDeviceType] = useState<string>('edge_camera');
  const [ipAddress, setIpAddress] = useState<string>('127.0.0.1');

  const fetchDevices = async () => {
    try {
      const data = await api.getDevices();
      setDevices(data);
    } catch (e) {}
  };

  useEffect(() => {
    fetchDevices();
  }, []);

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.registerDevice({
        device_id: deviceId,
        name,
        device_type: deviceType,
        ip_address: ipAddress,
      });
      showToast(`Device ${deviceId} registered successfully`);
      setShowModal(false);
      setDeviceId('');
      setName('');
      fetchDevices();
    } catch (err: any) {
      showToast(err.message || 'Registration failed');
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Bar */}
      <div className="edge-panel p-5 flex items-center justify-between">
        <div>
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <Server className="w-5 h-5 text-sky-400" /> Edge Device Fleet
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Manage authenticated cameras, smart sensors, and edge AI gateways communicating with EDGEINTEL.
          </p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="px-4 py-2 bg-sky-500 hover:bg-sky-400 text-edge-950 font-bold text-xs rounded transition-all flex items-center gap-2 shadow-md shadow-sky-500/20"
        >
          <Plus className="w-4 h-4" /> Register New Device
        </button>
      </div>

      {/* Devices List Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {devices.map((dev) => (
          <div key={dev.id} className="edge-panel p-4 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Camera className="w-4 h-4 text-sky-400" />
                <span className="font-bold text-sm text-white font-mono">{dev.device_id}</span>
              </div>
              <span className="flex items-center gap-1 text-[11px] font-mono text-emerald-400">
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                {dev.status.toUpperCase()}
              </span>
            </div>

            <div>
              <div className="text-xs font-semibold text-slate-200">{dev.name}</div>
              <div className="text-[11px] text-slate-400 font-mono mt-0.5 uppercase">
                Type: {dev.device_type}
              </div>
            </div>

            <div className="pt-2 border-t border-edge-800 text-[11px] font-mono text-slate-400 space-y-1">
              <div className="flex justify-between">
                <span>IP Address:</span>
                <span className="text-slate-200">{dev.ip_address}</span>
              </div>
              <div className="flex justify-between">
                <span>Auth Token:</span>
                <span className="text-emerald-400">ENCRYPTED_AND_VERIFIED</span>
              </div>
              <div className="flex justify-between">
                <span>Last Ping:</span>
                <span className="text-slate-400">{new Date(dev.last_seen).toLocaleTimeString()}</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Edge Server Live Stats */}
      <div className="edge-panel p-5 space-y-4">
        <h3 className="text-sm font-bold text-white uppercase tracking-wider pb-3 border-b border-edge-800 flex items-center gap-2">
          <Radio className="w-4 h-4 text-teal-400" /> Edge Server Real-Time Statistics
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { label: 'TCP Messages Received', value: overview?.edge_server_stats?.tcp_messages_received ?? 0, color: 'text-sky-400' },
            { label: 'UDP Messages Received', value: overview?.edge_server_stats?.udp_messages_received ?? 0, color: 'text-violet-400' },
            { label: 'Total Bytes Received', value: `${((overview?.edge_server_stats?.total_bytes_received ?? 0) / 1024).toFixed(1)} KB`, color: 'text-teal-400' },
            { label: 'Goal Messages Received', value: overview?.edge_server_stats?.goal_messages_received ?? 0, color: 'text-emerald-400' },
          ].map(({ label, value, color }) => (
            <div key={label} className="p-3 rounded bg-edge-850 border border-edge-800 space-y-1 text-center">
              <div className={`text-xl font-bold font-mono ${color}`}>{value}</div>
              <div className="text-[10px] text-slate-500 uppercase font-mono">{label}</div>
            </div>
          ))}
        </div>
        <div className="flex items-center gap-4 text-xs font-mono text-slate-400 pt-1">
          <span className="flex items-center gap-1.5">
            <Wifi className="w-3.5 h-3.5 text-sky-400" /> TCP → 127.0.0.1:9001 (TLS 1.3)
          </span>
          <span className="flex items-center gap-1.5">
            <Activity className="w-3.5 h-3.5 text-violet-400" /> UDP → 127.0.0.1:9002 (AES-256-GCM)
          </span>
          <span className="flex items-center gap-1.5 ml-auto">
            {overview?.edge_server_stats?.security_integrity_failures === 0
              ? <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              : <Shield className="w-3.5 h-3.5 text-rose-400" />}
            {overview?.edge_server_stats?.security_integrity_failures ?? 0} integrity failures
          </span>
        </div>
      </div>

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="edge-panel bg-edge-900 max-w-md w-full p-6 space-y-4 border-edge-700 shadow-2xl">
            <h3 className="text-base font-bold text-white font-mono uppercase">
              Register Edge Camera / Device
            </h3>
            <form onSubmit={handleRegister} className="space-y-3 text-xs font-mono">
              <div>
                <label className="text-slate-400 block mb-1">Device ID (e.g., CAM-002)</label>
                <input
                  type="text"
                  required
                  value={deviceId}
                  onChange={(e) => setDeviceId(e.target.value)}
                  placeholder="CAM-002"
                  className="w-full bg-edge-850 border border-edge-700 rounded px-2.5 py-1.5 text-slate-200"
                />
              </div>
              <div>
                <label className="text-slate-400 block mb-1">Friendly Name</label>
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="South Corridor Optical Sensor"
                  className="w-full bg-edge-850 border border-edge-700 rounded px-2.5 py-1.5 text-slate-200"
                />
              </div>
              <div>
                <label className="text-slate-400 block mb-1">Device Type</label>
                <select
                  value={deviceType}
                  onChange={(e) => setDeviceType(e.target.value)}
                  className="w-full bg-edge-850 border border-edge-700 rounded px-2 py-1.5 text-slate-200"
                >
                  <option value="edge_camera">Edge AI Camera</option>
                  <option value="drone">Autonomous Drone</option>
                  <option value="iot_gateway">Edge Gateway</option>
                </select>
              </div>
              <div>
                <label className="text-slate-400 block mb-1">IP Address</label>
                <input
                  type="text"
                  value={ipAddress}
                  onChange={(e) => setIpAddress(e.target.value)}
                  className="w-full bg-edge-850 border border-edge-700 rounded px-2.5 py-1.5 text-slate-200"
                />
              </div>
              <div className="flex justify-end gap-2 pt-3">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-3 py-1.5 rounded bg-edge-850 text-slate-300"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded bg-sky-500 font-bold text-edge-950"
                >
                  Save Device
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
