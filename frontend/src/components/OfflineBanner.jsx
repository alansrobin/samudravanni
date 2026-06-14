/**
 * Offline banner — shown when the device has no internet connection.
 */
import { WifiOff } from 'lucide-react';
import { useI18n } from '../i18n/i18n';

export default function OfflineBanner({ show }) {
  const { t } = useI18n();

  if (!show) return null;

  return (
    <div className="offline-banner fixed top-0 left-0 right-0 z-50 flex items-center justify-center gap-2 px-4 py-2.5 animate-slide-up">
      <WifiOff size={16} className="text-amber-400" />
      <span className="text-xs font-medium text-amber-200">
        {t('status_offline')} — {t('dash_offline_data')}
      </span>
    </div>
  );
}
