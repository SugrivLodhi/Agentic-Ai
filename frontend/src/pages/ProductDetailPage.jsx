import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { api } from '../api/client';
import ModelViewer from '../components/viewer/ModelViewer';
import AudioPlayer from '../components/audio/AudioPlayer';
import { useStore } from '../store/useStore';
import ChatWidget from '../components/chat/ChatWidget';

export default function ProductDetailPage() {
  const { id } = useParams();
  const { t } = useTranslation();
  const { addToCompare, addRecentlyViewed, setChatProductId } = useStore();
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    setLoading(true);
    api
      .getProduct(id)
      .then(({ data }) => {
        setProduct(data);
        addRecentlyViewed(data);
      })
      .catch(() => setError(t('common.error')))
      .finally(() => setLoading(false));
  }, [id, addRecentlyViewed, t]);

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-20 text-center text-gray-500">
        {t('common.loading')}
      </div>
    );
  }

  if (error || !product) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-20 text-center">
        <p className="text-red-400 mb-4">{error || 'Product not found'}</p>
        <Link to="/products" className="btn-primary">
          Back to Products
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="grid lg:grid-cols-2 gap-10">
        {/* 3D Viewer */}
        <ModelViewer images={product.images} modelUrl={product.model_3d_url} className="h-[400px] lg:h-[500px]" />

        {/* Details */}
        <div>
          <p className="text-accent-light text-sm font-medium uppercase tracking-wider mb-2">
            {product.category?.name} · {product.brand}
          </p>
          <h1 className="font-display text-3xl lg:text-4xl font-bold mb-4">{product.name}</h1>

          <div className="flex items-center gap-4 mb-6">
            <span className="text-3xl font-bold text-accent-light">
              ₹{product.price.toLocaleString('en-IN')}
            </span>
            <span className="text-yellow-400">{product.rating} ★</span>
          </div>

          <p className="text-gray-300 mb-6 leading-relaxed">{product.description}</p>

          <div className="flex flex-wrap gap-2 mb-6">
            {product.tags?.map((tag) => (
              <span
                key={tag}
                className="px-3 py-1 text-sm bg-surface-elevated border border-surface-border rounded-full"
              >
                {tag}
              </span>
            ))}
          </div>

          <div className="flex gap-3">
            <button onClick={() => addToCompare(product)} className="btn-secondary">
              Add to Compare
            </button>
            <Link
              to={`/assistant?product=${product.id}`}
              onClick={() => setChatProductId(product.id)}
              className="btn-primary"
            >
              Ask AI About This
            </Link>
          </div>
        </div>
      </div>

      {/* Specs & Audio */}
      <div className="grid lg:grid-cols-2 gap-8 mt-12">
        <div className="card">
          <h3 className="font-display font-semibold text-lg mb-4">Technical Specifications</h3>
          <dl className="space-y-3">
            {Object.entries(product.specs || {}).map(([key, value]) => (
              <div key={key} className="flex justify-between py-2 border-b border-surface-border">
                <dt className="text-gray-400 capitalize">{key.replace(/_/g, ' ')}</dt>
                <dd className="font-medium">{String(value)}</dd>
              </div>
            ))}
          </dl>
        </div>

        <div className="space-y-6">
          <AudioPlayer url={product.audio_url} title="Listen to Sample" />

          {product.review_summary && (
            <div className="card">
              <h3 className="font-display font-semibold text-lg mb-3">AI Review Summary</h3>
              <p className="text-gray-300 text-sm">{product.review_summary}</p>
            </div>
          )}

          {product.reviews?.length > 0 && (
            <div className="card">
              <h3 className="font-display font-semibold text-lg mb-4">Customer Reviews</h3>
              <div className="space-y-4">
                {product.reviews.slice(0, 3).map((review) => (
                  <div key={review.id} className="border-b border-surface-border pb-3 last:border-0">
                    <div className="flex justify-between mb-1">
                      <span className="font-medium">{review.author}</span>
                      <span className="text-yellow-400 text-sm">{review.rating} ★</span>
                    </div>
                    <p className="text-sm font-medium text-gray-300">{review.title}</p>
                    <p className="text-sm text-gray-400 mt-1">{review.content}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="mt-12 card">
        <h3 className="font-display font-semibold text-lg mb-4">Ask AI About This Product</h3>
        <ChatWidget compact productId={product.id} productName={product.name} />
      </div>
    </div>
  );
}
