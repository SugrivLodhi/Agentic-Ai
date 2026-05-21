import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { api } from '../api/client';
import { useStore } from '../store/useStore';

export default function ComparePage() {
  const { t, i18n } = useTranslation();
  const { compareList, removeFromCompare, clearCompare, language } = useStore();
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (compareList.length === 2) {
      setLoading(true);
      api
        .compare({
          product_id_a: compareList[0].id,
          product_id_b: compareList[1].id,
          language: language || i18n.language,
        })
        .then(({ data }) => setComparison(data))
        .catch(console.error)
        .finally(() => setLoading(false));
    } else {
      setComparison(null);
    }
  }, [compareList, language, i18n.language]);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="flex items-center justify-between mb-8">
        <h1 className="font-display text-4xl font-bold gradient-text">{t('compare.title')}</h1>
        {compareList.length > 0 && (
          <button onClick={clearCompare} className="btn-secondary text-sm">
            Clear Selection
          </button>
        )}
      </div>

      {compareList.length < 2 ? (
        <div className="card text-center py-16">
          <p className="text-gray-400 mb-4">{t('compare.select')}</p>
          <Link to="/products" className="btn-primary">
            Browse Products
          </Link>

          {compareList.length === 1 && (
            <div className="mt-8 max-w-sm mx-auto">
              <p className="text-sm text-gray-500 mb-2">Selected:</p>
              <div className="card p-4 flex items-center gap-4">
                <img
                  src={compareList[0].images?.[0]}
                  alt={compareList[0].name}
                  className="w-16 h-16 object-cover rounded-lg"
                />
                <div className="text-left">
                  <p className="font-medium">{compareList[0].name}</p>
                  <p className="text-accent-light text-sm">
                    ₹{compareList[0].price.toLocaleString('en-IN')}
                  </p>
                </div>
                <button
                  onClick={() => removeFromCompare(compareList[0].id)}
                  className="ml-auto text-gray-500 hover:text-red-400"
                >
                  ✕
                </button>
              </div>
            </div>
          )}
        </div>
      ) : loading ? (
        <p className="text-gray-500">{t('common.loading')}</p>
      ) : comparison ? (
        <div className="space-y-8">
          {/* Side by side products */}
          <div className="grid md:grid-cols-2 gap-6">
            {[comparison.product_a, comparison.product_b].map((product) => (
              <div key={product.id} className="card">
                <img
                  src={product.images?.[0]}
                  alt={product.name}
                  className="w-full h-48 object-cover rounded-lg mb-4 -mt-2"
                />
                <h3 className="font-display font-semibold text-xl">{product.name}</h3>
                <p className="text-accent-light font-bold text-2xl mt-2">
                  ₹{product.price.toLocaleString('en-IN')}
                </p>
                <p className="text-yellow-400 mt-1">{product.rating} ★</p>
                <Link to={`/products/${product.id}`} className="text-accent-light text-sm mt-3 inline-block">
                  View details →
                </Link>
              </div>
            ))}
          </div>

          {/* Spec comparison table */}
          <div className="card overflow-x-auto">
            <h3 className="font-display font-semibold text-lg mb-4">Specification Comparison</h3>
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-surface-border">
                  <th className="text-left py-3 text-gray-400">Spec</th>
                  <th className="text-left py-3">{comparison.product_a.name.split(' ').slice(0, 2).join(' ')}</th>
                  <th className="text-left py-3">{comparison.product_b.name.split(' ').slice(0, 2).join(' ')}</th>
                </tr>
              </thead>
              <tbody>
                {comparison.spec_comparison.map((row) => (
                  <tr key={row.key} className="border-b border-surface-border/50">
                    <td className="py-3 text-gray-400 capitalize">{row.key.replace(/_/g, ' ')}</td>
                    <td className={`py-3 ${row.winner === 'a' ? 'text-green-400 font-medium' : ''}`}>
                      {row.value_a}
                    </td>
                    <td className={`py-3 ${row.winner === 'b' ? 'text-green-400 font-medium' : ''}`}>
                      {row.value_b}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* AI summary */}
          <div className="card">
            <h3 className="font-display font-semibold text-lg mb-4">{t('compare.summary')}</h3>
            <div className="text-gray-300 whitespace-pre-wrap leading-relaxed">
              {comparison.ai_summary}
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}
