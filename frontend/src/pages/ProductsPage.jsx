import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { api } from '../api/client';
import ProductCard from '../components/products/ProductCard';
import SemanticSearchBar from '../components/search/SemanticSearchBar';
import { useStore } from '../store/useStore';

const CATEGORIES = [
  { slug: '', label: 'All' },
  { slug: 'guitars', label: 'Guitars' },
  { slug: 'keyboards', label: 'Keyboards' },
  { slug: 'drums', label: 'Drums' },
  { slug: 'strings', label: 'Strings' },
  { slug: 'studio', label: 'Studio' },
  { slug: 'indian-classical', label: 'Indian Classical' },
];

export default function ProductsPage() {
  const { t } = useTranslation();
  const { addToCompare } = useStore();
  const [products, setProducts] = useState([]);
  const [category, setCategory] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchProducts = (cat) => {
    setLoading(true);
    setError(null);
    const params = { limit: 50 };
    if (cat) params.category = cat;
    api
      .getProducts(params)
      .then(({ data }) => setProducts(data.items))
      .catch(() =>
        setError(
          'Cannot load products. Make sure the backend is running on http://localhost:8000'
        )
      )
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchProducts(category);
  }, [category]);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <h1 className="font-display text-4xl font-bold mb-2 gradient-text">{t('products.title')}</h1>
      <p className="text-gray-400 mb-8">Browse our AI-curated collection of premium instruments</p>

      <SemanticSearchBar
        onResults={(results) => {
          setProducts(results.map((r) => r.product));
        }}
        className="mb-8 max-w-xl"
      />

      <div className="flex flex-wrap gap-2 mb-8">
        {CATEGORIES.map(({ slug, label }) => (
          <button
            key={slug}
            onClick={() => setCategory(slug)}
            className={`px-4 py-2 rounded-full text-sm transition-colors ${
              category === slug
                ? 'bg-accent text-white'
                : 'bg-surface-elevated text-gray-400 hover:text-white border border-surface-border'
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {loading ? (
        <p className="text-gray-500">{t('common.loading')}</p>
      ) : error ? (
        <div className="card text-center py-10">
          <p className="text-red-400 mb-4">{error}</p>
          <button type="button" onClick={() => fetchProducts(category)} className="btn-primary">
            Retry
          </button>
        </div>
      ) : products.length === 0 ? (
        <p className="text-gray-500">No products found.</p>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} onCompare={addToCompare} />
          ))}
        </div>
      )}
    </div>
  );
}
