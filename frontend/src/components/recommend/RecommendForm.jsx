import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { api } from '../../api/client';
import ProductCard from '../products/ProductCard';
import { useStore } from '../../store/useStore';

const SKILL_LEVELS = ['beginner', 'intermediate', 'advanced'];
const GENRES = ['Bollywood', 'Classical', 'Rock', 'Jazz', 'Electronic', 'Devotional'];

export default function RecommendForm({ onResults }) {
  const { t, i18n } = useTranslation();
  const { language, addToCompare } = useStore();
  const [budget, setBudget] = useState(25000);
  const [skillLevel, setSkillLevel] = useState('beginner');
  const [genre, setGenre] = useState('Bollywood');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const { data } = await api.recommend({
        budget,
        skill_level: skillLevel,
        music_genre: genre,
        language: language || i18n.language,
      });
      setResult(data);
      onResults?.(data);
    } catch (err) {
      console.error('Recommendation failed:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <form onSubmit={handleSubmit} className="card space-y-4">
        <h3 className="font-display font-semibold text-lg">Find Your Perfect Instrument</h3>

        <div>
          <label className="block text-sm text-gray-400 mb-2">Budget (₹)</label>
          <input
            type="range"
            min={5000}
            max={100000}
            step={1000}
            value={budget}
            onChange={(e) => setBudget(Number(e.target.value))}
            className="w-full accent-accent"
          />
          <p className="text-accent-light font-semibold mt-1">₹{budget.toLocaleString('en-IN')}</p>
        </div>

        <div>
          <label className="block text-sm text-gray-400 mb-2">Skill Level</label>
          <div className="flex gap-2">
            {SKILL_LEVELS.map((level) => (
              <button
                key={level}
                type="button"
                onClick={() => setSkillLevel(level)}
                className={`px-4 py-2 rounded-lg text-sm capitalize transition-colors ${
                  skillLevel === level
                    ? 'bg-accent text-white'
                    : 'bg-surface-elevated text-gray-400 hover:text-white'
                }`}
              >
                {level}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="block text-sm text-gray-400 mb-2">Music Genre</label>
          <select
            value={genre}
            onChange={(e) => setGenre(e.target.value)}
            className="input-field"
          >
            {GENRES.map((g) => (
              <option key={g} value={g}>
                {g}
              </option>
            ))}
          </select>
        </div>

        <button type="submit" disabled={loading} className="btn-primary w-full">
          {loading ? t('common.loading') : 'Get Recommendations'}
        </button>
      </form>

      {result && (
        <div className="space-y-4">
          <div className="card">
            <h4 className="font-display font-semibold mb-2">AI Reasoning</h4>
            <p className="text-gray-300 text-sm whitespace-pre-wrap">{result.reasoning}</p>
          </div>
          <div className="grid md:grid-cols-3 gap-4">
            {result.recommendations.map((product) => (
              <ProductCard key={product.id} product={product} onCompare={addToCompare} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
