import { useState, useEffect } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { I18nProvider } from './i18n/i18n';
import { isAuthenticated } from './services/auth';
import { getQueuedCatches } from './db/offlineDb';
import api from './services/api';
import Navbar from './components/Navbar';
import OfflineBanner from './components/OfflineBanner';
import Dashboard from './pages/Dashboard';
import Login from './pages/Login';
import Register from './pages/Register';
import CatchLog from './pages/CatchLog';
import Settings from './pages/Settings';

function ProtectedRoute({ children }) {
  return isAuthenticated() ? children : <Navigate to="/login" replace />;
}

export default function App() {
  const [isOffline, setIsOffline] = useState(!navigator.onLine);

  useEffect(() => {
    const goOffline = () => setIsOffline(true);
    const goOnline = () => {
      setIsOffline(false);
      // Auto-sync queued catches when coming back online
      syncQueued();
    };
    window.addEventListener('offline', goOffline);
    window.addEventListener('online', goOnline);
    return () => {
      window.removeEventListener('offline', goOffline);
      window.removeEventListener('online', goOnline);
    };
  }, []);

  async function syncQueued() {
    try {
      const queued = await getQueuedCatches();
      if (queued.length === 0 || !isAuthenticated()) return;
      const items = queued.map(c => ({
        action: 'catch_log', payload: c, client_id: c.client_id,
      }));
      await api.post('/sync/push', { items });
      const { clearAllQueuedCatches } = await import('./db/offlineDb');
      await clearAllQueuedCatches();
    } catch { /* silent */ }
  }

  return (
    <I18nProvider>
      <OfflineBanner show={isOffline} />
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
        <Route path="/catch" element={<ProtectedRoute><CatchLog /></ProtectedRoute>} />
        <Route path="/settings" element={<ProtectedRoute><Settings /></ProtectedRoute>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
      {isAuthenticated() && <Navbar />}
    </I18nProvider>
  );
}
