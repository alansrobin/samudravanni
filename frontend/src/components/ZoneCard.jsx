/**
 * Zone detail card — shows prediction probability, safety, environmental data, and economics.
 */
import { useI18n } from '../i18n/i18n';
import { Thermometer, Wind, Waves, TrendingUp, Fuel, DollarSign } from 'lucide-react';

export default function ZoneCard({ zone, onClick }) {
  const { t } = useI18n();

  const safetyClass = {
    safe: 'badge-safe',
    moderate: 'badge-moderate',
    dangerous: 'badge-dangerous',
  }[zone.safety_label] || 'badge-moderate';

  const safetyText = {
    safe: t('zone_safe'),
    moderate: t('zone_moderate'),
    dangerous: t('zone_dangerous'),
  }[zone.safety_label] || zone.safety_label;

  const econText = {
    high: t('zone_econ_high'),
    medium: t('zone_econ_medium'),
    low: t('zone_econ_low'),
  }[zone.economic_recommendation] || '';

  const probPercent = Math.round(zone.probability * 100);

  return (
    <button
      onClick={() => onClick?.(zone)}
      className="glass w-full text-left p-4 hover:bg-white/[0.08] transition-all duration-200 cursor-pointer group"
      id={`zone-card-${zone.zone_id}`}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-semibold text-white truncate pr-2">{zone.name}</h3>
        <span className={`text-[10px] font-semibold px-2.5 py-1 rounded-full ${safetyClass}`}>
          {safetyText}
        </span>
      </div>

      {/* Probability bar */}
      <div className="mb-3">
        <div className="flex justify-between text-[11px] mb-1">
          <span className="text-slate-400">{t('zone_probability')}</span>
          <span className="text-ocean-300 font-bold">{probPercent}%</span>
        </div>
        <div className="h-1.5 bg-white/10 rounded-full overflow-hidden">
          <div
            className="h-full rounded-full transition-all duration-500"
            style={{
              width: `${probPercent}%`,
              background: `linear-gradient(90deg, ${probPercent > 70 ? '#22c55e' : probPercent > 40 ? '#f59e0b' : '#ef4444'}, #0ea5e9)`,
            }}
          />
        </div>
      </div>

      {/* Environmental metrics */}
      <div className="grid grid-cols-3 gap-2 mb-3">
        {zone.sst_celsius != null && (
          <div className="flex items-center gap-1.5 text-[11px]">
            <Thermometer size={13} className="text-orange-400" />
            <span className="text-slate-300">{zone.sst_celsius}°C</span>
          </div>
        )}
        {zone.wind_speed_kmh != null && (
          <div className="flex items-center gap-1.5 text-[11px]">
            <Wind size={13} className="text-sky-400" />
            <span className="text-slate-300">{zone.wind_speed_kmh} km/h</span>
          </div>
        )}
        {zone.wave_height_m != null && (
          <div className="flex items-center gap-1.5 text-[11px]">
            <Waves size={13} className="text-blue-400" />
            <span className="text-slate-300">{zone.wave_height_m}m</span>
          </div>
        )}
      </div>

      {/* Economics */}
      {zone.net_profit_inr != null && (
        <div className="flex items-center justify-between pt-2 border-t border-white/5">
          <div className="flex items-center gap-1.5 text-[11px]">
            <TrendingUp size={13} className="text-emerald-400" />
            <span className="text-slate-300">₹{Math.round(zone.net_profit_inr).toLocaleString('en-IN')}</span>
          </div>
          {econText && (
            <span className={`text-[10px] font-medium px-2 py-0.5 rounded-full ${
              zone.economic_recommendation === 'high' ? 'bg-emerald-500/20 text-emerald-400' :
              zone.economic_recommendation === 'medium' ? 'bg-amber-500/20 text-amber-400' :
              'bg-red-500/20 text-red-400'
            }`}>
              {econText}
            </span>
          )}
        </div>
      )}
    </button>
  );
}
