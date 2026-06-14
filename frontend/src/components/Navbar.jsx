/**
 * Bottom navigation bar — mobile-first PWA navigation.
 */
import { NavLink } from 'react-router-dom';
import { Map, Fish, Settings, Home } from 'lucide-react';
import { useI18n } from '../i18n/i18n';

export default function Navbar() {
  const { t } = useI18n();

  const links = [
    { to: '/', icon: Home, label: t('nav_home') },
    { to: '/catch', icon: Fish, label: t('nav_catch') },
    { to: '/settings', icon: Settings, label: t('nav_settings') },
  ];

  return (
    <nav className="nav-bottom fixed bottom-0 left-0 right-0 z-50 px-2 py-1 safe-area-pb">
      <div className="flex justify-around items-center max-w-lg mx-auto">
        {links.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex flex-col items-center gap-0.5 px-4 py-2 rounded-xl transition-all duration-200 ${
                isActive
                  ? 'text-ocean-400 bg-ocean-400/10'
                  : 'text-slate-400 hover:text-slate-200'
              }`
            }
          >
            <Icon size={22} strokeWidth={1.8} />
            <span className="text-[10px] font-medium">{label}</span>
          </NavLink>
        ))}
      </div>
    </nav>
  );
}
