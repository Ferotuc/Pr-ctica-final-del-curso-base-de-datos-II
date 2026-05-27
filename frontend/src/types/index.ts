export type Connection = {
  id: number;
  name: string;
  engine: string;
  host: string;
  port: number;
  database_name: string;
  user_name: string;
  status: string;
  health_status: string;
  created_at: string;
};

export type Metric = {
  id: number;
  db_id: number;
  cpu: number;
  memory: number;
  connections: number;
  locks: number;
  deadlocks: number;
  disk_usage: number;
  capture_time: string;
};

export type QueryLog = {
  id: number;
  query_text: string;
  duration_ms: number;
  classification: string;
  optimized_duration_ms?: number;
  recommendation?: string;
};

export type Backup = {
  id: number;
  backup_type: string;
  status: string;
  size_mb: number;
  duration_seconds: number;
  restore_point: string;
  remote_url?: string;
  sha256: string;
  sla_met: boolean;
  created_at: string;
};

export type AlertLog = {
  id: number;
  condition: string;
  severity: string;
  status: string;
  created_at: string;
};
