CREATE OR REPLACE VIEW vw_powerbi_kpis AS
SELECT
  (SELECT COUNT(*) FROM connections) AS total_motores,
  (SELECT COUNT(*) FROM connections WHERE health_status = 'Healthy') AS motores_saludables,
  (SELECT ROUND(AVG(cpu)::numeric, 2) FROM db_metrics) AS cpu_promedio,
  (SELECT COUNT(*) FROM alert_log WHERE status = 'OPEN') AS alertas_abiertas,
  (SELECT COUNT(*) FROM backup_history WHERE sla_met = true) AS respaldos_sla_ok;

CREATE OR REPLACE VIEW vw_powerbi_top_queries AS
SELECT
  id,
  db_id,
  duration_ms,
  classification,
  query_text,
  optimized_duration_ms,
  created_at
FROM query_log
ORDER BY duration_ms DESC
LIMIT 10;

CREATE OR REPLACE VIEW vw_powerbi_heatmap AS
SELECT
  EXTRACT(DOW FROM started_at) AS dia_semana,
  EXTRACT(HOUR FROM started_at) AS hora,
  COUNT(*) AS operaciones
FROM tx_log
GROUP BY 1, 2
ORDER BY 1, 2;

CREATE OR REPLACE VIEW vw_powerbi_backup_sla AS
SELECT
  id,
  backup_type,
  status,
  size_mb,
  duration_seconds,
  rpo_minutes,
  rto_minutes,
  sla_met,
  created_at
FROM backup_history;
