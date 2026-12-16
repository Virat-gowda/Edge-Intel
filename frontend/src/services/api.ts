const API_BASE = '/api';

export interface OverviewData {
  total_cameras: number;
  active_devices: number;
  objects_detected: number;
  messages_transmitted: number;
  total_bandwidth_bytes: number;
  traditional_bytes: number;
  goal_bytes: number;
  avg_latency_ms: number;
  data_reduction_pct: number;
  system_health: string;
  current_mode: string;
  current_protocol: string;
  is_transmitting: boolean;
  cpu_util_pct: number;
  mem_util_pct: number;
  edge_server_stats: any;
  recent_events: any[];
}

export interface DetectionConfig {
  active_goal: string;
  supported_goals: Record<string, { name: string; classes: string[]; description: string; roi?: number[] }>;
  confidence_threshold: number;
  custom_roi: number[] | null;
  active_model_adapter: string;
  supported_classes: string[];
}

export interface ExperimentItem {
  id: number;
  experiment_id: string;
  name: string;
  video_source: string;
  goal_type: string;
  protocol: string;
  duration_sec: number;
  traditional_bytes: number;
  goal_oriented_bytes: number;
  data_reduction_pct: number;
  traditional_latency_ms: number;
  goal_latency_ms: number;
  throughput_kbps: number;
  packet_loss_pct: number;
  cpu_util_pct: number;
  mem_util_pct: number;
  security_overhead_pct: number;
  simulated_delay_ms: number;
  simulated_loss_pct: number;
  created_at: string;
  notes: string;
}

export const api = {
  // Auth
  login: async (username: string, password: string) => {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });
    if (!res.ok) throw new Error('Invalid credentials');
    return res.json();
  },

  // Dashboard
  getOverview: async (): Promise<OverviewData> => {
    const res = await fetch(`${API_BASE}/dashboard/overview`);
    return res.json();
  },

  // Video
  getVideoStatus: async () => {
    const res = await fetch(`${API_BASE}/video/status`);
    return res.json();
  },

  controlVideo: async (action: string, source?: string, fps?: number) => {
    const res = await fetch(`${API_BASE}/video/control`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action, source, fps }),
    });
    return res.json();
  },

  uploadVideo: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${API_BASE}/video/upload`, {
      method: 'POST',
      body: formData,
    });
    return res.json();
  },

  // Detection
  getDetectionConfig: async (): Promise<DetectionConfig> => {
    const res = await fetch(`${API_BASE}/detection/config`);
    return res.json();
  },

  setDetectionGoal: async (goal_type: string, confidence_threshold?: number, custom_roi?: number[]) => {
    const res = await fetch(`${API_BASE}/detection/goal`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ goal_type, confidence_threshold, custom_roi }),
    });
    return res.json();
  },

  switchModelAdapter: async (adapter: string) => {
    const res = await fetch(`${API_BASE}/detection/model`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ adapter }),
    });
    return res.json();
  },

  // Communication
  startCommunication: async (config: {
    mode: string;
    protocol: string;
    camera_id?: string;
    target_goal?: string;
    encryption?: boolean;
    simulated_delay_ms?: number;
    simulated_packet_loss_pct?: number;
  }) => {
    const res = await fetch(`${API_BASE}/communication/start`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
    return res.json();
  },

  stopCommunication: async () => {
    const res = await fetch(`${API_BASE}/communication/stop`, {
      method: 'POST',
    });
    return res.json();
  },

  triggerStep: async () => {
    const res = await fetch(`${API_BASE}/communication/step`, {
      method: 'POST',
    });
    return res.json();
  },

  // Network
  getNetworkMetrics: async () => {
    const res = await fetch(`${API_BASE}/network/metrics`);
    return res.json();
  },

  // Experiments
  getExperimentHistory: async (): Promise<ExperimentItem[]> => {
    const res = await fetch(`${API_BASE}/experiments/history`);
    return res.json();
  },

  runExperiment: async (params: {
    name: string;
    video_source: string;
    goal_type: string;
    protocol: string;
    duration_sec: number;
    simulated_delay_ms?: number;
    simulated_loss_pct?: number;
    notes?: string;
  }): Promise<ExperimentItem> => {
    const res = await fetch(`${API_BASE}/experiments/run`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(params),
    });
    if (!res.ok) throw new Error('Experiment execution failed');
    return res.json();
  },

  // Devices
  getDevices: async () => {
    const res = await fetch(`${API_BASE}/devices`);
    return res.json();
  },

  registerDevice: async (device: { device_id: string; name: string; device_type: string; ip_address: string }) => {
    const res = await fetch(`${API_BASE}/devices`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(device),
    });
    return res.json();
  },

  // Security
  getSecurityStatus: async () => {
    const res = await fetch(`${API_BASE}/security/status`);
    return res.json();
  },

  // Reports
  exportCsvUrl: `${API_BASE}/reports/export/csv`,

  // -------------------------------------------------------------------------
  // Application Profiles
  // -------------------------------------------------------------------------
  getProfiles: async () => {
    const res = await fetch(`${API_BASE}/profiles`);
    return res.json();
  },

  getActiveProfile: async () => {
    const res = await fetch(`${API_BASE}/profiles/active`);
    return res.json();
  },

  activateProfile: async (profileId: string) => {
    const res = await fetch(`${API_BASE}/profiles/activate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ profile_id: profileId }),
    });
    return res.json();
  },

  createCustomProfile: async (profile: Record<string, any>) => {
    const res = await fetch(`${API_BASE}/profiles/create`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(profile),
    });
    return res.json();
  },

  // -------------------------------------------------------------------------
  // Industrial Intelligence
  // -------------------------------------------------------------------------
  getIndustrialStatus: async () => {
    const res = await fetch(`${API_BASE}/industrial/status`);
    return res.json();
  },

  getIndustrialConfig: async () => {
    const res = await fetch(`${API_BASE}/industrial/config`);
    return res.json();
  },

  updateIndustrialConfig: async (config: Record<string, any>) => {
    const res = await fetch(`${API_BASE}/industrial/config`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
    return res.json();
  },

  getDefects: async (params?: { instance_id?: string; limit?: number }) => {
    const qs = params ? '?' + new URLSearchParams(params as any).toString() : '';
    const res = await fetch(`${API_BASE}/industrial/defects${qs}`);
    return res.json();
  },

  getInspections: async (params?: { verdict?: string; limit?: number }) => {
    const qs = params ? '?' + new URLSearchParams(params as any).toString() : '';
    const res = await fetch(`${API_BASE}/industrial/inspections${qs}`);
    return res.json();
  },

  analyzeDetection: async (detection: Record<string, any>) => {
    const res = await fetch(`${API_BASE}/industrial/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(detection),
    });
    return res.json();
  },

  setInspectionRule: async (rule: Record<string, any>) => {
    const res = await fetch(`${API_BASE}/industrial/inspection-rule`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(rule),
    });
    return res.json();
  },

  // -------------------------------------------------------------------------
  // Object History & Identity
  // -------------------------------------------------------------------------
  getHistoryStats: async () => {
    const res = await fetch(`${API_BASE}/history/stats`);
    return res.json();
  },

  getObjectInstances: async (params?: {
    camera_id?: string;
    object_class?: string;
    condition?: string;
    limit?: number;
  }) => {
    const qs = params ? '?' + new URLSearchParams(params as any).toString() : '';
    const res = await fetch(`${API_BASE}/history/instances${qs}`);
    return res.json();
  },

  getObjectInstance: async (instanceId: string) => {
    const res = await fetch(`${API_BASE}/history/instances/${instanceId}`);
    return res.json();
  },

  verifyObjectInstance: async (instanceId: string, verifiedBy: string, verdict: string, notes?: string) => {
    const res = await fetch(`${API_BASE}/history/verify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ instance_id: instanceId, verified_by: verifiedBy, verdict, notes }),
    });
    return res.json();
  },

  cleanupHistory: async () => {
    const res = await fetch(`${API_BASE}/history/cleanup`, { method: 'DELETE' });
    return res.json();
  },

  // -------------------------------------------------------------------------
  // Robotics
  // -------------------------------------------------------------------------
  getRoboticsStatus: async () => {
    const res = await fetch(`${API_BASE}/robotics/status`);
    return res.json();
  },

  getRoboticsConfig: async () => {
    const res = await fetch(`${API_BASE}/robotics/config`);
    return res.json();
  },

  updateRoboticsConfig: async (config: Record<string, any>) => {
    const res = await fetch(`${API_BASE}/robotics/config`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
    return res.json();
  },

  getRobotTasks: async (params?: { status?: string; limit?: number }) => {
    const qs = params ? '?' + new URLSearchParams(params as any).toString() : '';
    const res = await fetch(`${API_BASE}/robotics/tasks${qs}`);
    return res.json();
  },

  executeRobotTask: async (taskId: string) => {
    const res = await fetch(`${API_BASE}/robotics/execute`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ task_id: taskId }),
    });
    return res.json();
  },

  clearRobotQueue: async () => {
    const res = await fetch(`${API_BASE}/robotics/queue`, { method: 'DELETE' });
    return res.json();
  },

  updateRobotWorkspace: async (workspace: Record<string, any>) => {
    const res = await fetch(`${API_BASE}/robotics/workspace`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(workspace),
    });
    return res.json();
  },
};
