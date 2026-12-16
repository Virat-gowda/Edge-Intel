export interface DomainDataset {
  profile_id: string;
  file: string;
  label: string;
  icon: string;
  description: string;
  objects: string[];
  goal: string;
  profile: string;
  color: 'sky' | 'emerald' | 'violet' | 'teal' | 'amber' | 'rose' | 'slate';
}

export const DOMAIN_DATASETS: DomainDataset[] = [
  {
    profile_id: 'smart_traffic',
    file: 'traffic_sample.mp4',
    label: 'Smart Traffic Intelligence',
    icon: '🚦',
    description: 'Moving vehicles (car, bus), pedestrians, and a restricted security zone. Demonstrates goal-oriented vehicle detection and intrusion alerting.',
    objects: ['car', 'bus', 'person'],
    goal: 'vehicle_detection',
    profile: 'smart_traffic',
    color: 'sky',
  },
  {
    profile_id: 'industrial_inspection',
    file: 'industrial_sample.mp4',
    label: 'Industrial Product Inspection',
    icon: '🔬',
    description: 'Conveyor belt with bottles, cups, and bowls. Includes simulated defect frames (crack/scratch markers) for defect detection testing.',
    objects: ['bottle', 'cup', 'bowl'],
    goal: 'product_inspection',
    profile: 'industrial_inspection',
    color: 'emerald',
  },
  {
    profile_id: 'robotic_pick_place',
    file: 'robotics_sample.mp4',
    label: 'Robotic Pick and Place',
    icon: '🤖',
    description: 'Animated robot arm moving objects between pickup zone, drop-off zone, and reject bin. Tests robot task planning and workspace validation.',
    objects: ['bottle', 'cup', 'scissors'],
    goal: 'object_positioning',
    profile: 'robotic_pick_place',
    color: 'violet',
  },
  {
    profile_id: 'object_pose_orientation',
    file: 'pose_sample.mp4',
    label: 'Object Pose & Orientation',
    icon: '📐',
    description: 'Three objects rotating at different angular velocities with orientation arrows and angle labels. Tests 2D pose estimation and angle tracking.',
    objects: ['bottle', 'cup', 'bowl'],
    goal: 'orientation_check',
    profile: 'object_pose_orientation',
    color: 'teal',
  },
  {
    profile_id: 'smart_warehouse',
    file: 'warehouse_sample.mp4',
    label: 'Smart Warehouse Intelligence',
    icon: '🏭',
    description: 'Warehouse shelves with labelled inventory items. Moving forklift and worker in the central aisle. Tests inventory tracking and zone monitoring.',
    objects: ['backpack', 'suitcase', 'bottle', 'laptop', 'person'],
    goal: 'inventory_tracking',
    profile: 'smart_warehouse',
    color: 'amber',
  },
  {
    profile_id: 'human_robot_collaboration',
    file: 'hrc_sample.mp4',
    label: 'Human-Robot Collaboration',
    icon: '🤝',
    description: 'Human worker gradually moving into the collaboration zone alongside a rotating robot arm. Triggers proximity alerts when distance drops below threshold.',
    objects: ['person'],
    goal: 'proximity_alert',
    profile: 'human_robot_collaboration',
    color: 'rose',
  },
  {
    profile_id: 'custom_ai',
    file: 'custom_sample.mp4',
    label: 'Custom AI Application',
    icon: '⚙️',
    description: 'Mixed general objects (laptop, bottle, cup, backpack, clock, chair) bouncing around the frame. Useful for testing any custom detection goal.',
    objects: ['laptop', 'bottle', 'cup', 'backpack', 'clock', 'chair'],
    goal: 'custom_object',
    profile: 'custom_ai',
    color: 'slate',
  },
];

export const colorMap: Record<string, string> = {
  sky:     'border-sky-500/30 hover:border-sky-500/60',
  emerald: 'border-emerald-500/30 hover:border-emerald-500/60',
  violet:  'border-violet-500/30 hover:border-violet-500/60',
  teal:    'border-teal-500/30 hover:border-teal-500/60',
  amber:   'border-amber-500/30 hover:border-amber-500/60',
  rose:    'border-rose-500/30 hover:border-rose-500/60',
  slate:   'border-slate-500/30 hover:border-slate-500/60',
};

export const badgeColorMap: Record<string, string> = {
  sky:     'bg-sky-500/15 text-sky-300 border-sky-500/30',
  emerald: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
  violet:  'bg-violet-500/15 text-violet-300 border-violet-500/30',
  teal:    'bg-teal-500/15 text-teal-300 border-teal-500/30',
  amber:   'bg-amber-500/15 text-amber-300 border-amber-500/30',
  rose:    'bg-rose-500/15 text-rose-300 border-rose-500/30',
  slate:   'bg-slate-500/15 text-slate-300 border-slate-500/30',
};
