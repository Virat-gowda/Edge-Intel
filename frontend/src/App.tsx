import React, { useState } from 'react';
import { AppProvider, useApp } from './context/AppContext';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';

// Original 10 Views
import { Overview } from './pages/Overview';
import { LiveMonitoring } from './pages/LiveMonitoring';
import { AIDetection } from './pages/AIDetection';
import { CommunicationEngine } from './pages/CommunicationEngine';
import { NetworkAnalytics } from './pages/NetworkAnalytics';
import { Experiments } from './pages/Experiments';
import { DeviceManagement } from './pages/DeviceManagement';
import { SecurityCenter } from './pages/SecurityCenter';
import { Reports } from './pages/Reports';
import { SystemSettings } from './pages/SystemSettings';

// Extension Views — Industrial Intelligence, Robotics, History
import { ApplicationProfiles } from './pages/ApplicationProfiles';
import { IndustrialIntelligence } from './pages/IndustrialIntelligence';
import { QualityInspection } from './pages/QualityInspection';
import { PoseOrientation } from './pages/PoseOrientation';
import { ObjectHistory } from './pages/ObjectHistory';
import { Robotics } from './pages/Robotics';
import { Datasets } from './pages/Datasets';

import { Radio, Lock, Shield, CheckCircle2 } from 'lucide-react';

const DashboardContent: React.FC = () => {
  const { activeTab, token, user, login, toastMessage } = useApp();
  const [username, setUsername] = useState<string>('admin');
  const [password, setPassword] = useState<string>('Admin123!');
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [loginError, setLoginError] = useState<string | null>(null);

  const handleLoginSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setLoginError(null);
    try {
      await login(username, password);
    } catch (err: any) {
      setLoginError(err.message || 'Login failed');
    } finally {
      setIsSubmitting(false);
    }
  };

  // If unauthenticated, show professional login screen
  if (!token && !user) {
    return (
      <div className="min-h-screen bg-edge-950 flex items-center justify-center p-4">
        <div className="edge-panel max-w-md w-full p-8 space-y-6 border-edge-800 shadow-2xl relative overflow-hidden">
          <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-sky-500 via-teal-400 to-sky-500" />
          
          <div className="text-center space-y-2">
            <div className="w-12 h-12 rounded-xl bg-gradient-to-tr from-sky-500 to-teal-400 mx-auto flex items-center justify-center shadow-lg shadow-sky-500/20">
              <Radio className="w-6 h-6 text-edge-950 font-bold" />
            </div>
            <h1 className="text-2xl font-bold tracking-wider text-white">EDGEINTEL</h1>
            <p className="text-xs text-slate-400 font-mono">
              AI Goal-Oriented Communication for Intelligent Edge Systems
            </p>
          </div>

          <form onSubmit={handleLoginSubmit} className="space-y-4 text-xs font-mono">
            {loginError && (
              <div className="p-2.5 rounded bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs">
                {loginError}
              </div>
            )}

            <div>
              <label className="text-slate-400 block mb-1 uppercase text-[10px]">Username</label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                className="w-full bg-edge-850 border border-edge-700 rounded px-3 py-2 text-slate-200 focus:outline-none focus:border-sky-500"
              />
            </div>

            <div>
              <label className="text-slate-400 block mb-1 uppercase text-[10px]">Password</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full bg-edge-850 border border-edge-700 rounded px-3 py-2 text-slate-200 focus:outline-none focus:border-sky-500"
              />
            </div>

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full py-2.5 rounded bg-sky-500 hover:bg-sky-400 disabled:opacity-50 text-edge-950 font-bold uppercase tracking-wider text-xs transition-all shadow-lg shadow-sky-500/20"
            >
              {isSubmitting ? 'Authenticating...' : 'Sign In to Edge Platform'}
            </button>

            <div className="text-center text-[11px] text-slate-500 pt-2 border-t border-edge-800">
              Default credentials: <span className="text-slate-300">admin</span> / <span className="text-slate-300">Admin123!</span>
            </div>
          </form>
        </div>
      </div>
    );
  }

  const renderActiveTab = () => {
    switch (activeTab) {
      case 'overview':
        return <Overview />;
      case 'live':
        return <LiveMonitoring />;
      case 'ai_detection':
        return <AIDetection />;
      case 'communication':
        return <CommunicationEngine />;
      case 'network':
        return <NetworkAnalytics />;
      case 'experiments':
        return <Experiments />;
      case 'devices':
        return <DeviceManagement />;
      case 'security':
        return <SecurityCenter />;
      case 'reports':
        return <Reports />;
      case 'settings':
        return <SystemSettings />;
      // Extension tabs
      case 'profiles':
        return <ApplicationProfiles />;
      case 'industrial':
        return <IndustrialIntelligence />;
      case 'quality':
        return <QualityInspection />;
      case 'pose':
        return <PoseOrientation />;
      case 'object_history':
        return <ObjectHistory />;
      case 'robotics':
        return <Robotics />;
      case 'datasets':
        return <Datasets />;
      default:
        return <Overview />;
    }
  };

  return (
    <div className="flex h-screen bg-edge-950 text-slate-100 overflow-hidden">
      <Sidebar />
      <div className="flex-1 flex flex-col overflow-hidden">
        <Header />
        <main className="flex-1 overflow-y-auto p-6">
          {renderActiveTab()}
        </main>
      </div>

      {/* Floating Toast Notification */}
      {toastMessage && (
        <div className="fixed top-16 right-6 px-4 py-2.5 rounded-md bg-edge-850 border border-sky-500/40 text-slate-100 text-xs font-mono shadow-2xl flex items-center gap-2 z-50 animate-fade-in">
          <CheckCircle2 className="w-4 h-4 text-sky-400" />
          <span>{toastMessage}</span>
        </div>
      )}
    </div>
  );
};

export function App() {
  return (
    <AppProvider>
      <DashboardContent />
    </AppProvider>
  );
}

export default App;
