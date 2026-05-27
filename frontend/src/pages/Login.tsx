import { ShieldCheck } from 'lucide-react';
import { FormEvent, useState } from 'react';
import { useAuth } from '../auth/AuthContext';

export function Login() {
  const { login } = useAuth();
  const [email, setEmail] = useState('admin@dataops.com');
  const [password, setPassword] = useState('Admin123!');
  const [error, setError] = useState('');

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError('');
    try {
      await login(email, password);
    } catch {
      setError('No se pudo iniciar sesion');
    }
  }

  return (
    <main className="login-shell">
      <form className="login-panel" onSubmit={submit}>
        <div className="brand-lockup">
          <ShieldCheck size={32} />
          <div>
            <h1>DataOps Control Center</h1>
            <p>Consola empresarial de monitoreo y recuperacion de bases de datos</p>
          </div>
        </div>
        <label>Correo</label>
        <input value={email} onChange={(event) => setEmail(event.target.value)} />
        <label>Contrasena</label>
        <input value={password} onChange={(event) => setPassword(event.target.value)} type="password" />
        {error && <p className="error">{error}</p>}
        <button className="primary-button">Ingresar</button>
      </form>
    </main>
  );
}
