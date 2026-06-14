import { createContext, useContext, useState, useCallback } from 'react';
import ml from './ml';
import en from './en';

const translations = { ml, en };

const I18nContext = createContext();

export function I18nProvider({ children }) {
  const [lang, setLang] = useState(() => {
    return localStorage.getItem('sv-lang') || 'ml';
  });

  const switchLang = useCallback((newLang) => {
    setLang(newLang);
    localStorage.setItem('sv-lang', newLang);
  }, []);

  const t = useCallback((key) => {
    return translations[lang]?.[key] || translations.en[key] || key;
  }, [lang]);

  return (
    <I18nContext.Provider value={{ lang, switchLang, t }}>
      {children}
    </I18nContext.Provider>
  );
}

export function useI18n() {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error('useI18n must be inside I18nProvider');
  return ctx;
}
