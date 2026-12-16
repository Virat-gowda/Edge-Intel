import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { api, OverviewData } from '../services/api';

interface AppContextType {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  token: string | null;
  user: any | null;
  login: (u: string, p: string) => Promise<void>;
  logout: () => void;
  overview: OverviewData | null;
  refreshOverview: () => Promise<void>;
  liveFrame: any | null;
  isWsConnected: boolean;
  toastMessage: string | null;
  showToast: (msg: string) => void;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export const AppProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [activeTab, setActiveTab] = useState<string>('overview');
  const [token, setToken] = useState<string | null>(localStorage.getItem('edgeintel_token'));
  const [user, setUser] = useState<any | null>(() => {
    const saved = localStorage.getItem('edgeintel_user');
    return saved ? JSON.parse(saved) : { username: 'admin', role: 'admin' };
  });
  const [overview, setOverview] = useState<OverviewData | null>(null);
  const [liveFrame, setLiveFrame] = useState<any | null>(null);
  const [isWsConnected, setIsWsConnected] = useState<boolean>(false);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3500);
  };

  const login = async (u: string, p: string) => {
    try {
      const data = await api.login(u, p);
      setToken(data.access_token);
      setUser(data.user);
      localStorage.setItem('edgeintel_token', data.access_token);
      localStorage.setItem('edgeintel_user', JSON.stringify(data.user));
      showToast('Logged in successfully');
    } catch (err: any) {
      showToast(err.message || 'Login failed');
      throw err;
    }
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('edgeintel_token');
    localStorage.removeItem('edgeintel_user');
  };

  const refreshOverview = async () => {
    try {
      const data = await api.getOverview();
      setOverview(data);
    } catch (e) {
      // ignore
    }
  };

  // Periodic poll for overview stats
  useEffect(() => {
    refreshOverview();
    const interval = setInterval(refreshOverview, 3000);
    return () => clearInterval(interval);
  }, []);

  // WebSocket Live Connection
  useEffect(() => {
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsHost = window.location.host;
    const wsUrl = `${wsProtocol}//${wsHost}/ws/live`;
    let ws: WebSocket | null = null;
    let reconnectTimeout: any = null;

    const connectWs = () => {
      try {
        ws = new WebSocket(wsUrl);
        ws.onopen = () => {
          setIsWsConnected(true);
        };
        ws.onmessage = (event) => {
          try {
            const parsed = JSON.parse(event.data);
            if (parsed.type === 'FRAME_UPDATE') {
              setLiveFrame(parsed.data);
            }
          } catch (e) {}
        };
        ws.onclose = () => {
          setIsWsConnected(false);
          reconnectTimeout = setTimeout(connectWs, 2000);
        };
        ws.onerror = () => {
          ws?.close();
        };
      } catch (e) {
        setIsWsConnected(false);
        reconnectTimeout = setTimeout(connectWs, 2000);
      }
    };

    connectWs();

    return () => {
      if (ws) ws.close();
      if (reconnectTimeout) clearTimeout(reconnectTimeout);
    };
  }, []);

  return (
    <AppContext.Provider
      value={{
        activeTab,
        setActiveTab,
        token,
        user,
        login,
        logout,
        overview,
        refreshOverview,
        liveFrame,
        isWsConnected,
        toastMessage,
        showToast,
      }}
    >
      {children}
    </AppContext.Provider>
  );
};

export const useApp = () => {
  const context = useContext(AppContext);
  if (!context) throw new Error('useApp must be used within AppProvider');
  return context;
};
