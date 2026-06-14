/**
 * Register page — create a new fisherman account.
 */
import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { UserPlus, Phone, Lock, User, Anchor, Ship } from 'lucide-react';
import { register } from '../services/auth';
import { useI18n } from '../i18n/i18n';

const BOAT_TYPES = ['Vallam', 'Thoni', 'Kettuvallam', 'Trawler', 'Gill-netter', 'Other'];
const HOME_PORTS = [
  'Thiruvananthapuram', 'Kollam', 'Alappuzha', 'Kochi',
  'Thrissur', 'Kozhikode', 'Kannur', 'Kasaragod',
  'Beypore', 'Ponnani', 'Munambam', 'Neendakara',
];

export default function Register() {
  const { t, lang, switchLang } = useI18n();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    name: '',
    phone: '',
    password: '',
    home_port: 'Thiruvananthapuram',
    boat_type: 'Vallam',
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await register(form);
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-4 py-12 relative">
      {/* Global Language Toggle */}
      <button
        onClick={() => switchLang(lang === 'ml' ? 'en' : 'ml')}
        className="absolute top-4 right-4 p-2 text-xs font-medium rounded-lg bg-white/5 text-slate-300 hover:bg-white/10 transition-colors border border-white/10"
      >
        {lang === 'ml' ? 'English' : 'മലയാളം'}
      </button>

      <div className="glass-strong w-full max-w-sm p-8 animate-fade-in">
        {/* Logo */}
        <div className="flex flex-col items-center mb-6">
          <div className="w-14 h-14 rounded-2xl bg-ocean-500/20 flex items-center justify-center mb-3 pulse-glow">
            <Anchor size={28} className="text-ocean-400" />
          </div>
          <h1 className="text-xl font-bold text-white">{t('auth_register')}</h1>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="flex flex-col gap-3.5">
          <div className="relative">
            <User size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
            <input
              type="text"
              value={form.name}
              onChange={update('name')}
              placeholder={t('auth_name')}
              className="input-ocean pl-11"
              required
              id="register-name"
            />
          </div>

          <div className="relative">
            <Phone size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
            <input
              type="tel"
              value={form.phone}
              onChange={update('phone')}
              placeholder={t('auth_phone')}
              className="input-ocean pl-11"
              required
              id="register-phone"
            />
          </div>

          <div className="relative">
            <Lock size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
            <input
              type="password"
              value={form.password}
              onChange={update('password')}
              placeholder={t('auth_password')}
              className="input-ocean pl-11"
              required
              minLength={4}
              id="register-password"
            />
          </div>

          <div className="relative">
            <Anchor size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
            <select
              value={form.home_port}
              onChange={update('home_port')}
              className="input-ocean pl-11 appearance-none"
              id="register-port"
            >
              {HOME_PORTS.map((port) => (
                <option key={port} value={port} className="bg-slate-900">{port}</option>
              ))}
            </select>
          </div>

          <div className="relative">
            <Ship size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
            <select
              value={form.boat_type}
              onChange={update('boat_type')}
              className="input-ocean pl-11 appearance-none"
              id="register-boat"
            >
              {BOAT_TYPES.map((bt) => (
                <option key={bt} value={bt} className="bg-slate-900">{bt}</option>
              ))}
            </select>
          </div>

          {error && (
            <div className="text-xs text-red-400 bg-red-400/10 px-3 py-2 rounded-lg">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="btn-ocean flex items-center justify-center gap-2 mt-1"
            id="register-submit"
          >
            <UserPlus size={18} />
            {loading ? '...' : t('auth_register')}
          </button>
        </form>

        {/* Login link */}
        <p className="text-center text-xs text-slate-400 mt-5">
          {t('auth_have_account')}{' '}
          <Link to="/login" className="text-ocean-400 hover:text-ocean-300 font-medium">
            {t('auth_login')}
          </Link>
        </p>
      </div>
    </div>
  );
}
