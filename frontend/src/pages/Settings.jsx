import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Settings as SettingsIcon, Globe, RefreshCw, Info, LogOut } from 'lucide-react';
import { useI18n } from '../i18n/i18n';
import { logout, getStoredUser } from '../services/auth';
import { getQueuedCatches } from '../db/offlineDb';
import api from '../services/api';

export default function Settings() {
  const { t, lang, switchLang } = useI18n();
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [queueCount, setQueueCount] = useState(0);
  const [syncing, setSyncing] = useState(false);
  const [syncResult, setSyncResult] = useState(null);

  useEffect(() => {
    setUser(getStoredUser());
    getQueuedCatches().then(q => setQueueCount(q.length));
  }, []);

  const handleSync = async () => {
    setSyncing(true); setSyncResult(null);
    try {
      const queued = await getQueuedCatches();
      if (queued.length === 0) { setSyncResult('No items to sync'); setSyncing(false); return; }
      const items = queued.map(c => ({ action: 'catch_log', payload: c, client_id: c.client_id }));
      const res = await api.post('/sync/push', { items });
      const { clearAllQueuedCatches } = await import('../db/offlineDb');
      await clearAllQueuedCatches();
      setSyncResult(`Synced ${res.data.synced}, skipped ${res.data.skipped}`);
      setQueueCount(0);
    } catch { setSyncResult('Sync failed — are you online?'); }
    setSyncing(false);
  };

  const handleLogout = () => { logout(); navigate('/login'); };

  return (
    <div className="min-h-screen pb-24 px-4 pt-6 max-w-lg mx-auto">
      <h1 className="text-xl font-bold text-white mb-6 flex items-center gap-2">
        <SettingsIcon size={24} className="text-ocean-400" /> {t('settings_title')}
      </h1>

      {/* Profile */}
      {user && (
        <div className="glass p-4 mb-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-ocean-500/20 flex items-center justify-center text-ocean-400 font-bold">{user.name?.charAt(0)}</div>
            <div>
              <p className="text-sm font-semibold text-white">{user.name}</p>
              <p className="text-xs text-slate-400">{user.phone} · {user.home_port}</p>
            </div>
          </div>
        </div>
      )}

      {/* Language */}
      <div className="glass p-4 mb-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Globe size={18} className="text-ocean-400" />
            <span className="text-sm text-white">{t('settings_language')}</span>
          </div>
          <div className="flex gap-1">
            {[['ml', 'മലയാളം'], ['en', 'English']].map(([code, label]) => (
              <button key={code} onClick={() => switchLang(code)}
                className={`text-xs px-3 py-1.5 rounded-lg transition-all ${lang === code ? 'bg-ocean-500 text-white' : 'bg-white/5 text-slate-400 hover:bg-white/10'}`}
              >{label}</button>
            ))}
          </div>
        </div>
      </div>

      {/* Sync */}
      <div className="glass p-4 mb-4">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-2">
            <RefreshCw size={18} className="text-ocean-400" />
            <span className="text-sm text-white">{t('settings_sync')}</span>
          </div>
          <span className="text-xs text-slate-400">{queueCount} queued</span>
        </div>
        <button onClick={handleSync} disabled={syncing || queueCount === 0}
          className="btn-ocean w-full text-sm flex items-center justify-center gap-2 mt-2"
        >
          <RefreshCw size={16} className={syncing ? 'animate-spin' : ''} />
          {syncing ? t('status_syncing') : 'Sync Now'}
        </button>
        {syncResult && <p className="text-xs text-slate-400 mt-2 text-center">{syncResult}</p>}
      </div>

      {/* About */}
      <div className="glass p-4 mb-4">
        <div className="flex items-center gap-2 mb-2">
          <Info size={18} className="text-ocean-400" />
          <span className="text-sm text-white">{t('settings_about')}</span>
        </div>
        <p className="text-xs text-slate-400">SamudraVaani v1.0.0</p>
        <p className="text-xs text-slate-500 mt-1">{t('app_tagline')}</p>
      </div>

      {/* Logout */}
      <button onClick={handleLogout} className="w-full glass p-4 flex items-center justify-center gap-2 text-red-400 hover:bg-red-400/10 transition-colors" id="logout-btn">
        <LogOut size={18} /> {t('auth_logout')}
      </button>
    </div>
  );
}
