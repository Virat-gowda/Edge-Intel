import React from 'react';
import { useApp } from '../context/AppContext';
import { ArrowDownRight, LogOut } from 'lucide-react';

export const Header: React.FC = () => {
  const { activeTab, overview, user, logout } = useApp();

  const titles: Record<string, string> = {
    overview:       'Operations Overview',
    live:           'Live Monitoring & Detection',
    ai_detection:   'AI Detection & Goal Policy',
    communication:  'Communication Engine',
    network:        'Network Analytics',
    experiments:    'Benchmarking & Experiments',
    devices:        'Edge Device Fleet',
    security:       'Security Center',
    reports:        'Reports & Telemetry',
    settings:       'System Configuration',
    profiles:       'Application Profiles',
    industrial:     'Industrial Intelligence',
    quality:        'Quality Inspection',
    pose:           'Pose & Orientation',
    object_history: 'Object History',
    robotics:       'Robotics Integration',
    datasets:       'Domain Dataset Registry',
  };

  const isGoalOriented = overview?.current_mode === 'goal_oriented';

  return (
    <header className="h-14 bg-edge-900 border-b border-edge-800 px-4 flex items-center justify-between gap-2 min-w-0">
      {/* Left: Title + mode badges */}
      <div className="flex items-center gap-2 min-w-0 flex-1">
        <h1 className="text-sm font-bold text-white tracking-wide whitespace-nowrap truncate">
          {titles[activeTab] || 'Dashboard'}
        </h1>

        {/* Mode pill — hidden on very small viewports */}
        <span
          className={`hidden sm:inline-flex shrink-0 px-2 py-0.5 rounded text-[10px] font-mono font-medium uppercase border ${
            isGoalOriented
              ? 'bg-teal-500/10 text-teal-300 border-teal-500/30'
              : 'bg-amber-500/10 text-amber-300 border-amber-500/30'
          }`}
        >
          {isGoalOriented ? 'Goal-Oriented' : 'Full-Frame'}
        </span>

        <span className="hidden sm:inline-flex shrink-0 px-2 py-0.5 rounded text-[10px] font-mono uppercase bg-sky-500/10 text-sky-400 border border-sky-500/20">
          {overview?.current_protocol || 'TCP'}
        </span>
      </div>

      {/* Right: Metrics + user */}
      <div className="flex items-center gap-3 shrink-0">
        {/* Bandwidth saved */}
        <div className="flex items-center gap-1.5 px-2.5 py-1 rounded bg-edge-850 border border-edge-800 text-xs font-mono shrink-0">
          <ArrowDownRight className="w-3.5 h-3.5 text-teal-400" />
          <span className="text-slate-400 hidden md:inline">Saved:</span>
          <span className="text-teal-400 font-bold">{overview?.data_reduction_pct ?? 0}%</span>
        </div>

        {/* CPU / RAM — only on large screens */}
        <div className="hidden lg:flex items-center gap-3 text-[11px] font-mono text-slate-500">
          <span>CPU <span className="text-slate-300">{overview?.cpu_util_pct ?? 0}%</span></span>
          <span>RAM <span className="text-slate-300">{overview?.mem_util_pct ?? 0}%</span></span>
        </div>

        {/* User badge */}
        <div className="flex items-center gap-2 pl-3 border-l border-edge-800">
          <div className="w-6 h-6 rounded-full bg-edge-800 border border-edge-700 flex items-center justify-center text-[11px] font-semibold text-sky-400 shrink-0">
            {user?.username?.[0]?.toUpperCase() || 'U'}
          </div>
          <div className="hidden sm:block text-xs">
            <div className="font-semibold text-slate-200 leading-none">{user?.username || 'Operator'}</div>
            <div className="text-[10px] text-slate-500 uppercase">{user?.role || 'Admin'}</div>
          </div>
          <button
            onClick={logout}
            title="Logout"
            className="p-1 text-slate-500 hover:text-slate-200 transition-colors"
          >
            <LogOut className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </header>
  );
};
