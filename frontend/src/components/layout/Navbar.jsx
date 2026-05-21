import { Link, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useStore } from '../../store/useStore';

const NAV_ITEMS = [
  { path: '/', labelKey: 'nav.home' },
  { path: '/products', labelKey: 'nav.products' },
  { path: '/assistant', labelKey: 'nav.assistant' },
  { path: '/compare', labelKey: 'nav.compare' },
];

export default function Navbar() {
  const { t, i18n } = useTranslation();
  const location = useLocation();
  const { compareList, language, setLanguage } = useStore();

  const toggleLanguage = () => {
    const next = language === 'en' ? 'hi' : 'en';
    setLanguage(next);
    i18n.changeLanguage(next);
  };

  return (
    <nav className="sticky top-0 z-50 border-b border-surface-border bg-surface/80 backdrop-blur-xl">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <Link to="/" className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-accent to-neon-pink flex items-center justify-center">
              <span className="text-sm font-bold">SF</span>
            </div>
            <span className="font-display font-bold text-lg gradient-text">SoundForge AI</span>
          </Link>

          <div className="hidden md:flex items-center gap-1">
            {NAV_ITEMS.map(({ path, labelKey }) => (
              <Link
                key={path}
                to={path}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  location.pathname === path
                    ? 'bg-accent/20 text-accent-light'
                    : 'text-gray-400 hover:text-white hover:bg-surface-elevated'
                }`}
              >
                {t(labelKey)}
                {path === '/compare' && compareList.length > 0 && (
                  <span className="ml-1.5 px-1.5 py-0.5 text-xs bg-accent rounded-full">
                    {compareList.length}
                  </span>
                )}
              </Link>
            ))}
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={toggleLanguage}
              className="btn-secondary text-sm py-1.5 px-3"
              aria-label="Toggle language"
            >
              {language === 'en' ? 'हिं' : 'EN'}
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
}
