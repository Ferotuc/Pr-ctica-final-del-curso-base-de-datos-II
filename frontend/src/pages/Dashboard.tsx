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

export function Dashboard() {
  const { logout } = useAuth();
  const [connections, setConnections] = useState<Connection[]>([]);
  const [metrics, setMetrics] = useState<Metric[]>([]);
  const [queries, setQueries] = useState<QueryLog[]>([]);
  const [backups, setBackups] = useState<Backup[]>([]);
  const [alerts, setAlerts] = useState<AlertLog[]>([]);
  const [kpis, setKpis] = useState<Kpis | null>(null);
  const [busy, setBusy] = useState(false);
  const [formMessage, setFormMessage] = useState('');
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
    const [connectionRows, kpiRows, queryRows, backupRows, alertRows] = await Promise.all([
      api<Connection[]>('/connections'),
      api<Kpis>('/bi/kpis'),
      api<QueryLog[]>('/queries/slow'),
      api<Backup[]>('/backups'),
      api<AlertLog[]>('/alerts')
    ]);
    setConnections(connectionRows);
    setKpis(kpiRows);
    setQueries(queryRows);
    setBackups(backupRows);
    setAlerts(alertRows);
    if (connectionRows[0]) {
      const metricRows = await api<Metric[]>(`/health/${connectionRows[0].id}`);
      setMetrics(metricRows.reverse());
    }
  }

  async function runAction(action: () => Promise<unknown>) {
    setBusy(true);
    try {
      await action();
      await load();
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
    await runAction(() => api(`/connections/${id}/test`, { method: 'POST' }));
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

  const latestConnection = connections[0];

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="logo-row">
          <Database />
          <strong>DataOps</strong>
        </div>
        <nav>
          <a className="active"><Gauge size={18} /> Operacion</a>
          <a><Search size={18} /> Consultas</a>
          <a><CloudUpload size={18} /> Respaldos</a>
          <a><Server size={18} /> Replicacion</a>
          <a><ShieldAlert size={18} /> Alertas</a>
        </nav>
        <button className="ghost-button" onClick={logout}>Cerrar sesion</button>
      </aside>

      <section className="content">
        <header className="topbar">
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
                <div className="row-item" key={item.id}>
                  <div>
                    <strong>{item.name}</strong>
                    <span>{item.engine} · {item.host}:{item.port}</span>
                  </div>
                  <div className="row-actions">
                    <StatusBadge value={item.health_status} />
                    <button onClick={() => testConnection(item.id)}>Probar</button>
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
            <div className="action-grid">
              <button onClick={() => runAction(() => api('/queries/analyze', { method: 'POST', body: JSON.stringify({ db_id: latestConnection?.id ?? 1, query_text: 'SELECT * FROM orders WHERE customer_id = 10', duration_ms: 1840, rows_returned: 9000 }) }))}>Analizar consulta lenta</button>
              <button onClick={() => queries[0] && runAction(() => api(`/queries/${queries[0].id}/optimize`, { method: 'POST' }))}>Optimizar consulta</button>
              <button onClick={() => runAction(() => api(`/concurrency/simulate?db_id=${latestConnection?.id ?? 1}&users=100`, { method: 'POST' }))}>Simular 100 usuarios</button>
              <button onClick={() => runAction(() => api('/backups/full', { method: 'POST', body: JSON.stringify({ db_id: latestConnection?.id ?? 1, restore_point: 'PRE_DEPLOY' }) }))}>Respaldo FULL</button>
              <button onClick={() => runAction(() => api('/backups/diff', { method: 'POST', body: JSON.stringify({ db_id: latestConnection?.id ?? 1, restore_point: 'PRE_TEST' }) }))}>Respaldo DIFF</button>
              <button onClick={() => runAction(() => api('/backups/inc', { method: 'POST', body: JSON.stringify({ db_id: latestConnection?.id ?? 1, restore_point: 'PRE_IMPORT' }) }))}>Respaldo INC</button>
              <button onClick={() => runAction(() => api('/replication/simulate-lag', { method: 'POST', body: JSON.stringify({ db_id: latestConnection?.id ?? 1, scenario: 'Carga alta', lag_seconds: 20 }) }))}>Retraso critico</button>
              <button onClick={() => runAction(() => api('/cache/comparison'))}>Comparar cache</button>
            </div>
          </div>

          <div className="panel">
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

          <div className="panel">
            <h2>Respaldos y SLA</h2>
            <ResponsiveContainer width="100%" height={220}>
              <AreaChart data={backups.slice().reverse()}>
                <XAxis dataKey="backup_type" />
                <YAxis />
                <Tooltip />
                <Area type="monotone" dataKey="duration_seconds" fill="#93c5fd" stroke="#2563eb" />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          <div className="panel wide">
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
