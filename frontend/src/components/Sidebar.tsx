import React from 'react';
import {
  LayoutDashboard,
  Video,
  Cpu,
  Radio,
  Activity,
  FlaskConical,
  Server,
  ShieldCheck,
  FileSpreadsheet,
  Settings,
  Wifi,
  WifiOff,
  Factory,
  History,
  Compass,
  ClipboardCheck,
  Bot,
  Layers,
  Database,
} from 'lucide-react';
import { useApp } from '../context/AppContext';

export const Sidebar: React.FC = () => {
  const { activeTab, setActiveTab, isWsConnected, overview } = useApp();

  const navGroups = [
    {
      label: 'Core Platform',
      items: [
        { id: 'overview', label: 'Overview', icon: LayoutDashboard },
        { id: 'live', label: 'Live Monitoring', icon: Video },
        { id: 'ai_detection', label: 'AI Detection', icon: Cpu },
        { id: 'communication', label: 'Communication Engine', icon: Radio },
        { id: 'network', label: 'Network Analytics', icon: Activity },
        { id: 'experiments', label: 'Experiments', icon: FlaskConical },
      ],
    },
    {
      label: 'Industrial Intelligence',
      items: [
        { id: 'datasets', label: 'Domain Datasets', icon: Database },
        { id: 'profiles', label: 'Application Profiles', icon: Layers },
        { id: 'industrial', label: 'Industrial Intelligence', icon: Factory },
        { id: 'quality', label: 'Quality Inspection', icon: ClipboardCheck },
        { id: 'pose', label: 'Pose & Orientation', icon: Compass },
        { id: 'object_history', label: 'Object History', icon: History },
        { id: 'robotics', label: 'Robotics', icon: Bot },
      ],
    },
    {
      label: 'Platform',
      items: [
        { id: 'devices', label: 'Device Management', icon: Server },
        { id: 'security', label: 'Security Center', icon: ShieldCheck },
        { id: 'reports', label: 'Reports', icon: FileSpreadsheet },
        { id: 'settings', label: 'System Settings', icon: Settings },
      ],
    },
  ];

  return (
    <aside className="w-64 bg-edge-900 border-r border-edge-800 flex flex-col justify-between select-none overflow-y-auto">
      <div>
        {/* Brand Header */}
        <div className="h-16 flex items-center px-6 border-b border-edge-800 gap-3 sticky top-0 bg-edge-900 z-10">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-tr from-sky-500 to-teal-400 flex items-center justify-center shadow-lg shadow-sky-500/20">
            <Radio className="w-5 h-5 text-edge-950 font-bold" />
          </div>
          <div>
            <div className="text-base font-bold tracking-wider text-white">EDGEINTEL</div>
            <div className="text-[10px] tracking-widest text-sky-400 font-mono font-semibold uppercase">Universal Edge AI</div>
          </div>
        </div>

        {/* Navigation Groups */}
        <nav className="p-3 space-y-4">
          {navGroups.map((group) => (
            <div key={group.label}>
              <div className="text-[9px] font-mono uppercase text-slate-600 tracking-widest px-3 mb-1">{group.label}</div>
              <div className="space-y-0.5">
                {group.items.map((item) => {
                  const Icon = item.icon;
                  const isActive = activeTab === item.id;
                  return (
                    <button
                      key={item.id}
                      onClick={() => setActiveTab(item.id)}
                      className={`w-full flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-all ${
                        isActive
                          ? 'bg-sky-500/15 text-sky-400 border border-sky-500/30 shadow-sm shadow-sky-500/10'
                          : 'text-slate-400 hover:text-slate-200 hover:bg-edge-850'
                      }`}
                    >
                      <Icon className={`w-4 h-4 flex-shrink-0 ${isActive ? 'text-sky-400' : 'text-slate-500'}`} />
                      <span className="truncate">{item.label}</span>
                    </button>
                  );
                })}
              </div>
            </div>
          ))}
        </nav>
      </div>

      {/* Edge Server Status Widget */}
      <div className="p-4 border-t border-edge-800 bg-edge-950/40">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-mono uppercase text-slate-400">Edge Server</span>
          <div className="flex items-center gap-1.5">
            {isWsConnected ? (
              <span className="flex items-center gap-1 text-[11px] font-mono text-emerald-400">
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                ONLINE
              </span>
            ) : (
              <span className="flex items-center gap-1 text-[11px] font-mono text-rose-400">
                <span className="w-2 h-2 rounded-full bg-rose-400" />
                OFFLINE
              </span>
            )}
          </div>
        </div>

        <div className="space-y-1 text-[11px] font-mono text-slate-400">
          <div className="flex justify-between">
            <span>TCP Socket:</span>
            <span className="text-slate-200">127.0.0.1:9001</span>
          </div>
          <div className="flex justify-between">
            <span>UDP Socket:</span>
            <span className="text-slate-200">127.0.0.1:9002</span>
          </div>
          <div className="flex justify-between">
            <span>Reduction:</span>
            <span className="text-teal-400 font-semibold">{overview?.data_reduction_pct ?? 0}%</span>
          </div>
        </div>
      </div>
    </aside>
  );
};
