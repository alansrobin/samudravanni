/**
 * Login page — ocean-themed authentication.
 */
import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { LogIn, Phone, Lock, Anchor } from 'lucide-react';
import { login } from '../services/auth';
import { useI18n } from '../i18n/i18n';

export default function Login() {
  const { t, lang, switchLang } = useI18n();
  const navigate = useNavigate();
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await login(phone, password);
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed');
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
        <div className="flex flex-col items-center mb-8">
          <div className="w-16 h-16 rounded-2xl bg-ocean-500/20 flex items-center justify-center mb-4 pulse-glow">
            <Anchor size={32} className="text-ocean-400" />
          </div>
          <h1 className="text-2xl font-bold text-white">{t('app_name')}</h1>
          <p className="text-xs text-slate-400 mt-1">{t('app_tagline')}</p>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <div className="relative">
            <Phone size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
            <input
              type="tel"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              placeholder={t('auth_phone')}
              className="input-ocean pl-11"
              required
              id="login-phone"
            />
          </div>

          <div className="relative">
            <Lock size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={t('auth_password')}
              className="input-ocean pl-11"
              required
              id="login-password"
            />
          </div>

          {error && (
            <div className="text-xs text-red-400 bg-red-400/10 px-3 py-2 rounded-lg">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="btn-ocean flex items-center justify-center gap-2"
            id="login-submit"
          >
            <LogIn size={18} />
            {loading ? '...' : t('auth_login')}
          </button>
        </form>

        {/* Register link */}
        <p className="text-center text-xs text-slate-400 mt-6">
          {t('auth_no_account')}{' '}
          <Link to="/register" className="text-ocean-400 hover:text-ocean-300 font-medium">
            {t('auth_register')}
          </Link>
        </p>
      </div>
    </div>
  );
}
