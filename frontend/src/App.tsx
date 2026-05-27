import { useAuth } from './auth/AuthContext';
import { Dashboard } from './pages/Dashboard';
import { Login } from './pages/Login';
import './styles.css';

export function App() {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? <Dashboard /> : <Login />;
}
