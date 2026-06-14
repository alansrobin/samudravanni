/**
 * Dashboard page — full-screen Leaflet map with AI prediction zones overlay.
 */
import { useState, useEffect, useCallback } from 'react';
import { MapContainer, TileLayer, Polygon, Popup, useMap } from 'react-leaflet';
import { RefreshCw } from 'lucide-react';
import api from '../services/api';
import { cacheZones, getCachedZones } from '../db/offlineDb';
import { useI18n } from '../i18n/i18n';
import ZoneCard from '../components/ZoneCard';
import LoadingSpinner from '../components/LoadingSpinner';

// Kerala coast center
const KERALA_CENTER = [10.0, 76.2];
const DEFAULT_ZOOM = 8;

const SAFETY_COLORS = {
  safe: { fill: '#22c55e', border: '#4ade80' },
  moderate: { fill: '#f59e0b', border: '#fbbf24' },
  dangerous: { fill: '#ef4444', border: '#f87171' },
};

function FlyToZone({ zone }) {
  const map = useMap();
  useEffect(() => {
    if (zone) {
      map.flyTo([zone.center_lat, zone.center_lon], 11, { duration: 1 });
    }
  }, [zone, map]);
  return null;
}

export default function Dashboard() {
  const { t, lang, switchLang } = useI18n();
  const [zones, setZones] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isOfflineData, setIsOfflineData] = useState(false);
  const [selectedZone, setSelectedZone] = useState(null);
  const [refreshing, setRefreshing] = useState(false);

  const fetchZones = useCallback(async () => {
    try {
      const res = await api.get('/prediction/zones');
      setZones(res.data);
      setIsOfflineData(false);
      // Cache for offline
      await cacheZones(res.data);
    } catch {
      // Fallback to cached data
      const cached = await getCachedZones();
      if (cached.length > 0) {
        setZones(cached);
        setIsOfflineData(true);
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchZones();
  }, [fetchZones]);

  const handleRefresh = async () => {
    setRefreshing(true);
    await fetchZones();
    setRefreshing(false);
  };

  const handleZoneClick = (zone) => {
    setSelectedZone(zone);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <LoadingSpinner text={t('dash_loading')} />
      </div>
    );
  }

  return (
    <div className="min-h-screen pb-20">
      {/* Header */}
      <header className="sticky top-0 z-40 glass-strong px-4 py-3">
        <div className="flex items-center justify-between max-w-7xl mx-auto">
          <div>
            <h1 className="text-lg font-bold text-white flex items-center gap-2">
              🌊 {t('app_name')}
            </h1>
            <p className="text-[11px] text-slate-400 mt-0.5">{t('dash_subtitle')}</p>
          </div>
          <div className="flex items-center gap-2">
            {isOfflineData && (
              <span className="text-[10px] bg-amber-500/20 text-amber-400 px-2 py-1 rounded-full">
                {t('status_offline')}
              </span>
            )}
            <button
              onClick={handleRefresh}
              disabled={refreshing}
              className="p-2 rounded-lg hover:bg-white/10 transition-colors"
              id="refresh-zones-btn"
            >
              <RefreshCw size={18} className={`text-slate-300 ${refreshing ? 'animate-spin' : ''}`} />
            </button>
          </div>
        </div>
      </header>

      {/* Map + Cards Layout */}
      <div className="flex flex-col lg:flex-row gap-4 p-4 max-w-7xl mx-auto">
        {/* Map */}
        <div className="flex-1 min-h-[50vh] lg:min-h-[75vh] rounded-2xl overflow-hidden shadow-ocean pulse-glow">
          <MapContainer
            center={KERALA_CENTER}
            zoom={DEFAULT_ZOOM}
            className="w-full h-full min-h-[50vh] lg:min-h-[75vh]"
            zoomControl={true}
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />

            {selectedZone && <FlyToZone zone={selectedZone} />}

            {zones.map((zone) => {
              const colors = SAFETY_COLORS[zone.safety_label] || SAFETY_COLORS.moderate;
              const coords = Array.isArray(zone.coordinates) ? zone.coordinates : [];

              return (
                <Polygon
                  key={zone.zone_id}
                  positions={coords}
                  pathOptions={{
                    color: colors.border,
                    fillColor: colors.fill,
                    fillOpacity: 0.3,
                    weight: 2,
                  }}
                  eventHandlers={{
                    click: () => setSelectedZone(zone),
                  }}
                >
                  <Popup>
                    <div className="text-sm">
                      <strong>{zone.name}</strong>
                      <br />
                      {t('zone_probability')}: {Math.round(zone.probability * 100)}%
                      <br />
                      {t('zone_safety')}: {zone.safety_label}
                    </div>
                  </Popup>
                </Polygon>
              );
            })}
          </MapContainer>
        </div>

        {/* Zone Cards Sidebar */}
        <div className="lg:w-80 flex flex-col gap-3">
          <h2 className="text-sm font-semibold text-slate-300 px-1">
            {t('dash_title')} ({zones.length})
          </h2>

          {zones.length === 0 ? (
            <div className="glass p-6 text-center">
              <p className="text-sm text-slate-400">{t('dash_no_zones')}</p>
            </div>
          ) : (
            <div className="flex flex-col gap-2 max-h-[70vh] overflow-y-auto pr-1">
              {zones.map((zone) => (
                <ZoneCard
                  key={zone.zone_id}
                  zone={zone}
                  onClick={handleZoneClick}
                />
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
