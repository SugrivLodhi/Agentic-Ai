import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { api } from '../../api/client';
import VoiceSearch from '../search/VoiceSearch';

export default function SemanticSearchBar({ onResults, className = '' }) {
  const { t } = useTranslation();
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSearch = async (searchQuery) => {
    const q = searchQuery || query;
    if (!q.trim()) return;

    setLoading(true);
    try {
      const { data } = await api.semanticSearch({ query: q, limit: 6 });
      onResults?.(data.results, q);
    } catch (err) {
      console.error('Semantic search failed:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    handleSearch();
  };

  return (
    <form onSubmit={handleSubmit} className={`flex gap-2 ${className}`}>
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder={t('hero.search')}
        className="input-field flex-1"
      />
      <VoiceSearch onResult={(text) => { setQuery(text); handleSearch(text); }} />
      <button type="submit" disabled={loading} className="btn-primary whitespace-nowrap">
        {loading ? t('common.loading') : 'Search'}
      </button>
    </form>
  );
}
