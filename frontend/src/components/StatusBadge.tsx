export function StatusBadge({ value }: { value: string }) {
  const labels: Record<string, string> = {
    Healthy: 'Saludable',
    Warning: 'Advertencia',
    Critical: 'Critico',
    SUCCESS: 'Exitoso',
    ERROR: 'Error',
    ACTIVE: 'Activo',
    INACTIVE: 'Inactivo',
    OPEN: 'Abierta',
    RESOLVED: 'Resuelta'
  };
  const key = value.toLowerCase();
  return <span className={`status status-${key}`}>{labels[value] ?? value}</span>;
}
