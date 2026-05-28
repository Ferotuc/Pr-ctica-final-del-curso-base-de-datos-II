import { Activity, AlertTriangle, CloudUpload, Database, Gauge, RefreshCcw, Search, Server, ShieldAlert, Zap } from 'lucide-react';
import type { ReactNode } from 'react';
import { useEffect, useMemo, useState } from 'react';
import { Area, AreaChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { StatusBadge } from '../components/StatusBadge';
import type { AlertLog, Backup, Connection, Metric, QueryLog } from '../types';

type Kpis = {
  availability_percent: number;
  target_availability: number;
  average_cpu: number;
  cache_hit_ratio: number;
  backup_sla_met: boolean;
};

type ReplicationRow = {
  id: number;
  db_id: number;
  scenario: string;
  lag_seconds: number;
  status: string;
  captured_at: string;
};

export function Dashboard() {
  const { logout } = useAuth();
  const [connections, setConnections] = useState<Connection[]>([]);
  const [metrics, setMetrics] = useState<Metric[]>([]);
  const [queries, setQueries] = useState<QueryLog[]>([]);
  const [backups, setBackups] = useState<Backup[]>([]);
  const [replicationRows, setReplicationRows] = useState<ReplicationRow[]>([]);
  const [alerts, setAlerts] = useState<AlertLog[]>([]);
  const [kpis, setKpis] = useState<Kpis | null>(null);
  const [busy, setBusy] = useState(false);
  const [formMessage, setFormMessage] = useState('');
  const [actionMessage, setActionMessage] = useState('');
  const [backupMessage, setBackupMessage] = useState('');
  const [selectedConnectionId, setSelectedConnectionId] = useState<number | null>(null);
  const [activeModule, setActiveModule] = useState('operacion');
  const [connectionForm, setConnectionForm] = useState({
    name: 'Oracle Fernando',
    engine: 'Oracle',
    host: 'host.docker.internal',
    port: 1521,
    database_name: 'FREEPDB1',
    user_name: 'system',
    password: ''
  });

  async function load() {
    const [connectionRows, kpiRows, queryRows, backupRows, replicationData, alertRows] = await Promise.all([
      api<Connection[]>('/connections'),
      api<Kpis>('/bi/kpis'),
      api<QueryLog[]>('/queries/slow'),
      api<Backup[]>('/backups'),
      api<ReplicationRow[]>('/replication/status'),
      api<AlertLog[]>('/alerts')
    ]);
    setConnections(connectionRows);
    setKpis(kpiRows);
    setQueries(queryRows);
    setBackups(backupRows);
    setReplicationRows(replicationData);
    setAlerts(alertRows);
    setSelectedConnectionId((current) => current ?? connectionRows[0]?.id ?? null);
    if (connectionRows[0]) {
      const metricRows = await api<Metric[]>(`/health/${connectionRows[0].id}`);
      setMetrics(metricRows.reverse());
    }
  }

  async function runAction(action: () => Promise<unknown>, successMessage?: string, errorMessage?: string) {
    setBusy(true);
    if (successMessage) {
      setActionMessage('Ejecutando accion...');
    }
    try {
      await action();
      await load();
      if (successMessage) {
        setActionMessage(successMessage);
      }
    } catch (error) {
      if (errorMessage) {
        setActionMessage(errorMessage);
      }
      throw error;
    } finally {
      setBusy(false);
    }
  }

  async function createConnection() {
    setFormMessage('');
    try {
      await runAction(() => api('/connections', {
        method: 'POST',
        body: JSON.stringify(connectionForm)
      }));
      setConnectionForm((current) => ({ ...current, password: '' }));
      setFormMessage('Motor registrado. Revisa la lista de motores registrados y presiona Probar.');
    } catch (error) {
      setFormMessage('No se pudo conectar. Verifica motor, host, puerto, base, usuario, contrasena y que el servicio este encendido.');
    }
  }

  async function testConnection(id: number) {
    const target = connections.find((item) => item.id === id);
    setSelectedConnectionId(id);
    await runAction(
      () => api(`/connections/${id}/test`, { method: 'POST' }),
      `Motor activo para la demo: ${target?.name ?? `ID ${id}`}. Ya puedes ejecutar las acciones de demostracion.`,
      'No se pudo probar ese motor. Verifica que el servicio este encendido y que las credenciales sean correctas.'
    ).catch(() => undefined);
  }

  useEffect(() => {
    load().catch(() => undefined);
    const timer = window.setInterval(() => load().catch(() => undefined), 30000);
    return () => window.clearInterval(timer);
  }, []);

  const healthSummary = useMemo(() => ({
    healthy: connections.filter((item) => item.health_status === 'Healthy').length,
    warning: connections.filter((item) => item.health_status === 'Warning').length,
    critical: connections.filter((item) => item.health_status === 'Critical').length
  }), [connections]);

  const activeConnection = connections.find((item) => item.id === selectedConnectionId) ?? connections[0];
  const activeConnectionId = activeConnection?.id ?? 1;

  async function runDemoAction(action: () => Promise<unknown>, successMessage: string) {
    await runAction(
      action,
      successMessage,
      'La accion no se pudo completar. Revisa que el backend este encendido y vuelve a probar.'
    ).catch(() => undefined);
  }

  async function runBackupAction(action: () => Promise<unknown>, successMessage: string) {
    setBusy(true);
    setBackupMessage('Procesando solicitud de recuperacion...');
    try {
      await action();
      await load();
      setBackupMessage(successMessage);
    } catch (error) {
      setBackupMessage('No se pudo completar la accion de backup. Revisa el backend o intenta de nuevo.');
    } finally {
      setBusy(false);
    }
  }

  const navItems: { id: string; label: string; icon: ReactNode }[] = [
    { id: 'operacion', label: 'Operacion', icon: <Gauge size={18} /> },
    { id: 'consultas', label: 'Consultas', icon: <Search size={18} /> },
    { id: 'respaldos', label: 'Respaldos', icon: <CloudUpload size={18} /> },
    { id: 'replicacion', label: 'Replicacion', icon: <Server size={18} /> },
    { id: 'alertas', label: 'Alertas', icon: <ShieldAlert size={18} /> }
  ];

  function navigateTo(moduleId: string) {
    setActiveModule(moduleId);
    document.getElementById(`module-${moduleId}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="logo-row">
          <Database />
          <strong>DataOps</strong>
        </div>
        <nav>
          {navItems.map((item) => (
            <button className={activeModule === item.id ? 'active' : ''} key={item.id} onClick={() => navigateTo(item.id)}>
              {item.icon} {item.label}
            </button>
          ))}
        </nav>
        <button className="ghost-button" onClick={logout}>Cerrar sesion</button>
      </aside>

      <section className="content">
        <header className="topbar" id="module-operacion">
          <div>
            <h1>Centro de control operacional</h1>
            <p>Monitoreo, recuperacion, concurrencia, cache y BI en una sola consola.</p>
          </div>
          <button className="icon-button" onClick={() => runAction(() => api('/health/run', { method: 'POST' }))} disabled={busy} title="Ejecutar health check">
            <RefreshCcw size={18} />
          </button>
        </header>

        <section className="kpi-grid">
          <Kpi icon={<Activity />} label="Disponibilidad" value={`${kpis?.availability_percent ?? 100}%`} accent="green" />
          <Kpi icon={<Gauge />} label="CPU promedio" value={`${kpis?.average_cpu ?? 0}%`} accent="amber" />
          <Kpi icon={<Zap />} label="Aciertos de cache" value={`${Math.round((kpis?.cache_hit_ratio ?? 0) * 100)}%`} accent="blue" />
          <Kpi icon={<AlertTriangle />} label="Alertas abiertas" value={String(alerts.filter((item) => item.status === 'OPEN').length)} accent="red" />
        </section>

        <section className="module-grid">
          <div className="panel wide">
            <div className="panel-header">
              <h2>Verificacion de salud en tiempo real</h2>
              <div className="health-pills">
                <span>{healthSummary.healthy} Saludable</span>
                <span>{healthSummary.warning} Advertencia</span>
                <span>{healthSummary.critical} Critico</span>
              </div>
            </div>
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={metrics}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="capture_time" hide />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="cpu" stroke="#2563eb" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="memory" stroke="#16a34a" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="disk_usage" stroke="#dc2626" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>

          <div className="panel">
            <h2>Motores registrados</h2>
            <div className="table-list">
              {connections.map((item) => (
                <div className={`row-item ${item.id === activeConnection?.id ? 'row-item-active' : ''}`} key={item.id}>
                  <div>
                    <strong>{item.name}</strong>
                    <span>{item.engine} · {item.host}:{item.port}</span>
                  </div>
                  <div className="row-actions">
                    <StatusBadge value={item.health_status} />
                    <button onClick={() => testConnection(item.id)} disabled={busy}>
                      {item.id === activeConnection?.id ? 'Activo' : 'Probar'}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="panel">
            <h2>Registrar motor real</h2>
            <div className="connection-form">
              <label>
                <span>Alias</span>
                <input value={connectionForm.name} onChange={(event) => setConnectionForm({ ...connectionForm, name: event.target.value })} placeholder="SQL Server AgenciaVuelos" />
              </label>
              <label>
                <span>Motor</span>
                <select value={connectionForm.engine} onChange={(event) => setConnectionForm({ ...connectionForm, engine: event.target.value })}>
                  <option>PostgreSQL</option>
                  <option>Oracle</option>
                  <option>SQL Server</option>
                </select>
              </label>
              <label>
                <span>Host</span>
                <input value={connectionForm.host} onChange={(event) => setConnectionForm({ ...connectionForm, host: event.target.value })} placeholder="host.docker.internal" />
              </label>
              <label>
                <span>Puerto</span>
                <input type="number" value={connectionForm.port} onChange={(event) => setConnectionForm({ ...connectionForm, port: Number(event.target.value) })} placeholder="1433" />
              </label>
              <label>
                <span>Base/Servicio</span>
                <input value={connectionForm.database_name} onChange={(event) => setConnectionForm({ ...connectionForm, database_name: event.target.value })} placeholder="AgenciaVuelos" />
              </label>
              <label>
                <span>Usuario</span>
                <input value={connectionForm.user_name} onChange={(event) => setConnectionForm({ ...connectionForm, user_name: event.target.value })} placeholder="dataops_user" />
              </label>
              <label>
                <span>Contrasena</span>
                <input type="password" value={connectionForm.password} onChange={(event) => setConnectionForm({ ...connectionForm, password: event.target.value })} placeholder="DataOps123!" />
              </label>
              <button onClick={createConnection} disabled={busy || !connectionForm.password}>Guardar y probar</button>
              {formMessage && <p className="form-message">{formMessage}</p>}
            </div>
          </div>

          <div className="panel">
            <h2>Acciones de demostracion</h2>
            <p className="action-context">
              Motor activo: <strong>{activeConnection ? `${activeConnection.name} (${activeConnection.engine})` : 'sin motor registrado'}</strong>
            </p>
            <div className="action-grid">
              <button disabled={busy} onClick={() => runDemoAction(() => api('/queries/analyze', { method: 'POST', body: JSON.stringify({ db_id: activeConnectionId, query_text: 'SELECT * FROM orders WHERE customer_id = 10', duration_ms: 1840, rows_returned: 9000 }) }), 'Consulta lenta registrada. Mira la lista de consultas lentas principales.')}>Analizar consulta lenta</button>
              <button disabled={busy || !queries[0]} onClick={() => runDemoAction(() => api(`/queries/${queries[0].id}/optimize`, { method: 'POST' }), 'Consulta optimizada. Ahora debe aparecer el tiempo optimizado en la lista.')}>Optimizar consulta</button>
              <button disabled={busy} onClick={() => runDemoAction(() => api(`/concurrency/simulate?db_id=${activeConnectionId}&users=100`, { method: 'POST' }), 'Simulacion de 100 usuarios completada. Revisa CPU, alertas y salud.')}>Simular 100 usuarios</button>
              <button disabled={busy} onClick={() => runDemoAction(() => api('/backups/full', { method: 'POST', body: JSON.stringify({ db_id: activeConnectionId, restore_point: 'PRE_DEPLOY' }) }), 'Respaldo FULL creado. Revisa la grafica de Respaldos y SLA.')}>Respaldo FULL</button>
              <button disabled={busy} onClick={() => runDemoAction(() => api('/backups/diff', { method: 'POST', body: JSON.stringify({ db_id: activeConnectionId, restore_point: 'PRE_TEST' }) }), 'Respaldo DIFF creado. Se agrega a la cadena de recuperacion.')}>Respaldo DIFF</button>
              <button disabled={busy} onClick={() => runDemoAction(() => api('/backups/inc', { method: 'POST', body: JSON.stringify({ db_id: activeConnectionId, restore_point: 'PRE_IMPORT' }) }), 'Respaldo INC creado. Revisa la secuencia FULL, DIFF e INC.')}>Respaldo INC</button>
              <button disabled={busy} onClick={() => runDemoAction(() => api('/replication/simulate-lag', { method: 'POST', body: JSON.stringify({ db_id: activeConnectionId, scenario: 'Carga alta', lag_seconds: 20 }) }), 'Retraso critico simulado. Este caso defiende replicacion y disponibilidad.')}>Retraso critico</button>
              <button disabled={busy} onClick={() => runDemoAction(() => api('/cache/comparison'), 'Comparacion de cache ejecutada. Revisa el KPI de aciertos de cache.')}>Comparar cache</button>
            </div>
            {actionMessage && <p className="action-message">{actionMessage}</p>}
          </div>

          <div className="panel" id="module-consultas">
            <h2>Consultas lentas principales</h2>
            <div className="table-list compact">
              {queries.map((item) => (
                <div className="row-item" key={item.id}>
                  <div>
                    <strong>{item.duration_ms} ms</strong>
                    <span>{item.classification}</span>
                  </div>
                  <span>{item.optimized_duration_ms ? `${item.optimized_duration_ms} ms opt.` : 'Pendiente'}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="panel" id="module-respaldos">
            <h2>Respaldos y SLA</h2>
            <ResponsiveContainer width="100%" height={220}>
              <AreaChart data={backups.slice().reverse()}>
                <XAxis dataKey="backup_type" />
                <YAxis />
                <Tooltip />
                <Area type="monotone" dataKey="duration_seconds" fill="#93c5fd" stroke="#2563eb" />
              </AreaChart>
            </ResponsiveContainer>
            <div className="backup-list">
              {backups.slice(0, 4).map((item) => (
                <div className="backup-card" key={item.id}>
                  <div>
                    <strong>{item.backup_type} · {item.restore_point}</strong>
                    <span>{item.size_mb} MB · SHA256 {item.sha256.slice(0, 12)} · RPO {item.rpo_minutes}m · RTO {item.rto_minutes}m</span>
                    <small>{item.remote_url ?? 'Pendiente de replicacion a nube/local'}</small>
                  </div>
                  <div className="backup-actions">
                    <button disabled={busy} onClick={() => runBackupAction(() => api(`/backups/${item.id}/integrity`), `Integridad verificada para backup #${item.id}. Hash SHA256 valido.`)}>Verificar</button>
                    <button disabled={busy} onClick={() => runBackupAction(() => api(`/backups/${item.id}/upload-s3`, { method: 'POST' }), `Backup #${item.id} replicado a destino nube/local auditable.`)}>Nube</button>
                    <button disabled={busy} onClick={() => runBackupAction(() => api(`/backups/${item.id}/restore`, { method: 'POST' }), `Restauracion ejecutada desde backup #${item.id}. RPO/RTO registrados.`)}>Restaurar</button>
                  </div>
                </div>
              ))}
              {backups.length === 0 && (
                <div className="empty-state">Ejecuta FULL, DIFF o INC para crear evidencia de copias de seguridad.</div>
              )}
            </div>
            {backupMessage && <p className="action-message">{backupMessage}</p>}
          </div>

          <div className="panel" id="module-replicacion">
            <div className="panel-header">
              <h2>Replicacion</h2>
              <button className="mini-action" disabled={busy} onClick={() => runDemoAction(() => api('/replication/simulate-lag', { method: 'POST', body: JSON.stringify({ db_id: activeConnectionId, scenario: 'Carga alta', lag_seconds: 20 }) }), 'Retraso critico simulado. Revisa el estado de replicacion y el motor de alertas.')}>Simular lag</button>
            </div>
            <div className="table-list compact">
              {replicationRows.slice(0, 5).map((item) => (
                <div className="row-item" key={item.id}>
                  <div>
                    <strong>{item.scenario}</strong>
                    <span>{item.lag_seconds}s de retraso</span>
                  </div>
                  <StatusBadge value={item.status} />
                </div>
              ))}
              {replicationRows.length === 0 && (
                <div className="empty-state">Presiona Simular lag para crear evidencia de replicacion.</div>
              )}
            </div>
          </div>

          <div className="panel wide" id="module-alertas">
            <h2>Motor de alertas</h2>
            <div className="alert-list">
              {alerts.slice(0, 8).map((item) => (
                <div className="alert-row" key={item.id}>
                  <StatusBadge value={item.severity} />
                  <span>{item.condition}</span>
                  <small>{item.status}</small>
                </div>
              ))}
            </div>
          </div>
        </section>
      </section>
    </main>
  );
}

function Kpi({ icon, label, value, accent }: { icon: ReactNode; label: string; value: string; accent: string }) {
  return (
    <div className={`kpi kpi-${accent}`}>
      {icon}
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}
