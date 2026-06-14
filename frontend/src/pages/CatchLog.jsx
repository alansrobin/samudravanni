import { useState, useEffect, useCallback } from 'react';
import { MapContainer, TileLayer, Marker, useMapEvents } from 'react-leaflet';
import { Fish, Scale, MapPin, FileText, Check, WifiOff } from 'lucide-react';
import api from '../services/api';
import { queueCatch, getQueuedCatches } from '../db/offlineDb';
import { useI18n } from '../i18n/i18n';

const SPECIES = ['Sardine','Mackerel','Tuna','Seer Fish','Prawns','Squid','Pomfret','Anchovy','Other'];

function LocationPicker({ position, onPick }) {
  useMapEvents({ click(e) { onPick([e.latlng.lat, e.latlng.lng]); } });
  return position ? <Marker position={position} /> : null;
}

export default function CatchLog() {
  const { t } = useI18n();
  const [form, setForm] = useState({ species: 'Sardine', weight_kg: '', notes: '' });
  const [position, setPosition] = useState(null);
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);
  const [queueCount, setQueueCount] = useState(0);
  const update = (f) => (e) => setForm({ ...form, [f]: e.target.value });

  const loadHistory = useCallback(async () => {
    try { setHistory((await api.get('/catch')).data); } catch {}
    setQueueCount((await getQueuedCatches()).length);
  }, []);

  useEffect(() => {
    loadHistory();
    navigator.geolocation?.getCurrentPosition(
      (p) => setPosition([p.coords.latitude, p.coords.longitude]),
      () => setPosition([9.93, 76.26])
    );
  }, [loadHistory]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!position) return;
    setLoading(true); setStatus(null);
    const data = { latitude: position[0], longitude: position[1], species: form.species, weight_kg: parseFloat(form.weight_kg) || 0, notes: form.notes };
    try {
      if (!navigator.onLine) throw new Error('offline');
      await api.post('/catch', data); setStatus('success');
    } catch { await queueCatch(data); setStatus('offline'); }
    setLoading(false);
    setForm({ species: 'Sardine', weight_kg: '', notes: '' });
    loadHistory();
  };

  return (
    <div className="min-h-screen pb-24 px-4 pt-6 max-w-2xl mx-auto">
      <h1 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
        <Fish size={24} className="text-ocean-400" /> {t('catch_title')}
      </h1>
      <div className="glass p-1 mb-4">
        <div className="h-48 rounded-xl overflow-hidden">
          <MapContainer center={position || [9.93, 76.26]} zoom={10} className="w-full h-full" zoomControl={false}>
            <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
            <LocationPicker position={position} onPick={setPosition} />
          </MapContainer>
        </div>
        <p className="text-[10px] text-slate-500 text-center mt-1.5 mb-1">
          <MapPin size={11} className="inline mr-1" />
          {position ? `${position[0].toFixed(3)}, ${position[1].toFixed(3)}` : '—'}
        </p>
      </div>
      <form onSubmit={handleSubmit} className="glass p-5 flex flex-col gap-3.5 mb-4">
        <div className="relative">
          <Fish size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
          <select value={form.species} onChange={update('species')} className="input-ocean pl-11 appearance-none" id="catch-species">
            {SPECIES.map(s => <option key={s} value={s} className="bg-slate-900">{s}</option>)}
          </select>
        </div>
        <div className="relative">
          <Scale size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
          <input type="number" step="0.1" min="0" value={form.weight_kg} onChange={update('weight_kg')} placeholder={t('catch_weight')} className="input-ocean pl-11" id="catch-weight" />
        </div>
        <div className="relative">
          <FileText size={16} className="absolute left-4 top-3.5 text-slate-500" />
          <textarea value={form.notes} onChange={update('notes')} placeholder={t('catch_notes')} className="input-ocean pl-11 min-h-[60px] resize-none" id="catch-notes" />
        </div>
        <button type="submit" disabled={loading || !position} className="btn-ocean flex items-center justify-center gap-2" id="catch-submit">
          {loading ? '...' : <><Check size={18} /> {t('catch_submit')}</>}
        </button>
        {status === 'success' && <div className="flex items-center gap-2 text-xs text-emerald-400 bg-emerald-400/10 px-3 py-2 rounded-lg animate-fade-in"><Check size={14} /> {t('catch_success')}</div>}
        {status === 'offline' && <div className="flex items-center gap-2 text-xs text-amber-400 bg-amber-400/10 px-3 py-2 rounded-lg animate-fade-in"><WifiOff size={14} /> {t('catch_saved_offline')}</div>}
      </form>
      {queueCount > 0 && <div className="glass p-3 mb-4 flex items-center gap-2 text-xs text-amber-300"><WifiOff size={14} /> {queueCount} catch(es) queued for sync</div>}
      {history.length > 0 && (
        <div className="glass p-4">
          <h2 className="text-sm font-semibold text-slate-300 mb-3">{t('catch_history')}</h2>
          <div className="flex flex-col gap-2 max-h-60 overflow-y-auto">
            {history.map(c => (
              <div key={c.id} className="flex items-center justify-between text-xs bg-white/5 rounded-lg px-3 py-2">
                <div><span className="font-medium text-white">{c.species}</span><span className="text-slate-400 ml-2">{c.weight_kg} kg</span></div>
                <span className="text-slate-500">{new Date(c.timestamp).toLocaleDateString()}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
