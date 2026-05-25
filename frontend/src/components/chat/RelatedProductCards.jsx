import ProductImage from '../products/ProductImage';

const RELATED_REQUEST =
  /\b(similar|related|alternative|alternatives|other products|show me products|show similar|see similar|compare|recommend|cheaper options|other options|product options|which products|view products)\b/i;

export function userWantsRelatedProducts(text) {
  return RELATED_REQUEST.test(text || '');
}

export function filterRelatedSources(sources, excludeProductId = null) {
  if (!sources?.length) return [];

  return sources.filter(
    (item, index, arr) =>
      item.product_id &&
      item.product_id !== excludeProductId &&
      arr.findIndex((s) => s.product_id === item.product_id) === index
  );
}

function ProductLinkCard({ product }) {
  const detailUrl = `/products/${product.product_id}`;

  return (
    <a
      href={detailUrl}
      target="_blank"
      rel="noopener noreferrer"
      className="flex gap-3 p-2.5 rounded-lg bg-surface border border-surface-border hover:border-accent/50 hover:bg-surface-elevated transition-colors group"
    >
      <div className="w-16 h-16 shrink-0 rounded-md overflow-hidden bg-surface-elevated">
        <ProductImage
          src={product.image}
          alt={product.product_name}
          category={product.category?.toLowerCase?.()?.replace(/\s+/g, '-')}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
        />
      </div>

      <div className="min-w-0 flex-1">
        <p className="font-medium text-gray-100 text-sm leading-tight group-hover:text-accent-light transition-colors">
          {product.product_name}
        </p>
        <p className="text-xs text-gray-400 mt-0.5">
          {[product.brand, product.category].filter(Boolean).join(' · ')}
        </p>
        {(product.price != null || product.rating != null) && (
          <p className="text-xs mt-1">
            {product.price != null && (
              <span className="text-accent-light font-semibold">
                ₹{Number(product.price).toLocaleString('en-IN')}
              </span>
            )}
            {product.rating != null && (
              <span className="text-yellow-400 ml-2">{product.rating} ★</span>
            )}
          </p>
        )}
        {product.snippet && (
          <p className="text-xs text-gray-500 mt-1 line-clamp-2">{product.snippet}</p>
        )}
        <span className="inline-block text-xs text-accent-light mt-1.5 group-hover:underline">
          View details & chat →
        </span>
      </div>
    </a>
  );
}

export function RelatedProductsPrompt({ onShow }) {
  return (
    <div className="mt-3 pt-3 border-t border-surface-border">
      <button
        type="button"
        onClick={onShow}
        className="text-xs text-accent-light hover:text-accent hover:underline transition-colors"
      >
        Do you want to see similar products?
      </button>
    </div>
  );
}

export default function RelatedProductCards({ sources, excludeProductId = null }) {
  const unique = filterRelatedSources(sources, excludeProductId);
  if (!unique.length) return null;

  return (
    <div className="mt-3 pt-3 border-t border-surface-border">
      <p className="text-xs text-gray-400 mb-2">Similar products — opens in a new tab:</p>
      <div className="space-y-2">
        {unique.map((product) => (
          <ProductLinkCard key={product.product_id} product={product} />
        ))}
      </div>
    </div>
  );
}
