import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import ProductImage from './ProductImage';

export default function ProductCard({ product, onCompare }) {
  const { t } = useTranslation();

  return (
    <div className="card group overflow-hidden">
      <div className="aspect-[4/3] -mx-6 -mt-6 mb-4 overflow-hidden bg-surface-elevated">
        <ProductImage
          src={product.images?.[0]}
          alt={product.name}
          category={product.category?.slug}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
        />
      </div>

      <div className="flex items-start justify-between gap-2 mb-2">
        <div>
          <p className="text-xs text-accent-light font-medium uppercase tracking-wider">
            {product.category?.name || product.brand}
          </p>
          <h3 className="font-display font-semibold text-lg leading-tight mt-1">{product.name}</h3>
        </div>
        <span className="text-yellow-400 text-sm whitespace-nowrap">
          {t('common.rating', { rating: product.rating })}
        </span>
      </div>

      <p className="text-gray-400 text-sm line-clamp-2 mb-4">{product.description}</p>

      <div className="flex flex-wrap gap-1.5 mb-4">
        {product.tags?.slice(0, 3).map((tag) => (
          <span
            key={tag}
            className="px-2 py-0.5 text-xs bg-surface-elevated border border-surface-border rounded-full text-gray-400"
          >
            {tag}
          </span>
        ))}
      </div>

      <div className="flex items-center justify-between pt-4 border-t border-surface-border">
        <span className="font-display font-bold text-xl text-accent-light">
          {t('common.price', { price: product.price.toLocaleString('en-IN') })}
        </span>
        <div className="flex gap-2">
          <button onClick={() => onCompare?.(product)} className="btn-secondary text-sm py-1.5 px-3">
            {t('products.addCompare')}
          </button>
          <Link to={`/products/${product.id}`} className="btn-primary text-sm py-1.5 px-3">
            {t('products.viewDetails')}
          </Link>
        </div>
      </div>
    </div>
  );
}
