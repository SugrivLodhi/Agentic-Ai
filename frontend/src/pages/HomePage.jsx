import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { api } from '../api/client';
import ProductCard from '../components/products/ProductCard';
import ProductImage from '../components/products/ProductImage';
import SemanticSearchBar from '../components/search/SemanticSearchBar';
import RecommendForm from '../components/recommend/RecommendForm';
import { useStore } from '../store/useStore';

export default function HomePage() {
  const { t } = useTranslation();
  const { addToCompare, recentlyViewed } = useStore();
  const [products, setProducts] = useState([]);
  const [searchResults, setSearchResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    api
      .getProducts({ limit: 6 })
      .then(({ data }) => setProducts(data.items))
      .catch(() =>
        setError('Cannot load products. Start the backend: uvicorn on port 8000')
      )
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      {/* Hero */}
      <section className="text-center mb-16">
        <h1 className="font-display text-5xl md:text-7xl font-bold mb-4 gradient-text animate-float">
          {t('hero.title')}
        </h1>
        <p className="text-xl text-gray-400 mb-8 max-w-2xl mx-auto">{t('hero.subtitle')}</p>

        <SemanticSearchBar
          onResults={(results) => setSearchResults(results)}
          className="max-w-2xl mx-auto mb-6"
        />

        <Link to="/products" className="btn-primary inline-block">
          {t('hero.cta')}
        </Link>
      </section>

      {/* Semantic search results */}
      {searchResults && (
        <section className="mb-16">
          <h2 className="font-display text-2xl font-semibold mb-6">Search Results</h2>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {searchResults.map(({ product, score }) => (
              <div key={product.id} className="relative">
                <span className="absolute top-2 right-2 z-10 text-xs bg-accent/80 px-2 py-1 rounded">
                  {(score * 100).toFixed(0)}% match
                </span>
                <ProductCard product={product} onCompare={addToCompare} />
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Featured products */}
      <section className="mb-16">
        <div className="flex items-center justify-between mb-6">
          <h2 className="font-display text-2xl font-semibold">Featured Instruments</h2>
          <Link to="/products" className="text-accent-light hover:text-accent text-sm">
            View all →
          </Link>
        </div>
        {loading ? (
          <p className="text-gray-500">{t('common.loading')}</p>
        ) : error ? (
          <p className="text-red-400 text-sm">{error}</p>
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {products.map((product) => (
              <ProductCard key={product.id} product={product} onCompare={addToCompare} />
            ))}
          </div>
        )}
      </section>

      {/* Recently viewed */}
      {recentlyViewed.length > 0 && (
        <section className="mb-16">
          <h2 className="font-display text-2xl font-semibold mb-6">Recently Viewed</h2>
          <div className="grid md:grid-cols-3 lg:grid-cols-6 gap-4">
            {recentlyViewed.map((product) => (
              <Link
                key={product.id}
                to={`/products/${product.id}`}
                className="card p-3 text-center hover:border-accent/50"
              >
                <ProductImage
                  src={product.images?.[0]}
                  alt={product.name}
                  category={product.category?.slug}
                  className="w-full aspect-square object-cover rounded-lg mb-2"
                />
                <p className="text-xs font-medium line-clamp-2">{product.name}</p>
              </Link>
            ))}
          </div>
        </section>
      )}

      {/* Recommendation assistant */}
      <section>
        <h2 className="font-display text-2xl font-semibold mb-6">AI Recommendation Assistant</h2>
        <RecommendForm />
      </section>
    </div>
  );
}
