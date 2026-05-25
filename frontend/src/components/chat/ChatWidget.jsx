import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { api } from '../../api/client';
import { useStore } from '../../store/useStore';
import VoiceSearch from '../search/VoiceSearch';
import RelatedProductCards, {
  RelatedProductsPrompt,
  filterRelatedSources,
  userWantsRelatedProducts,
} from './RelatedProductCards';

const SUGGESTIONS = {
  default: [
    'Best guitar for beginners under ₹25000?',
    'Compare Yamaha FG800 vs Fender Stratocaster',
    'Keyboard for classical music practice',
  ],
  product: (name) => [
    `Tell me about ${name}`,
    `What are cheaper alternatives to ${name}?`,
    `Compare ${name} with similar products`,
  ],
};

export default function ChatWidget({ compact = false, productId: productIdProp = null, productName = null }) {
  const { t } = useTranslation();
  const { language, chatHistory, addChatMessage, chatProductId, compareList, recentlyViewed } = useStore();
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [revealedRelated, setRevealedRelated] = useState(() => new Set());

  const activeProductId = productIdProp ?? chatProductId;
  const contextProductIds = [
    ...compareList.map((p) => p.id),
    ...recentlyViewed.map((p) => p.id),
  ].filter((id, index, arr) => id !== activeProductId && arr.indexOf(id) === index);

  useEffect(() => {
    if (chatHistory.length === 0) {
      setRevealedRelated(new Set());
    }
  }, [chatHistory.length]);

  const revealRelated = (messageIndex) => {
    setRevealedRelated((prev) => new Set(prev).add(messageIndex));
  };

  const sendMessage = async (text) => {
    const message = text || input;
    if (!message.trim()) return;

    const assistantIndex = chatHistory.length + 1;
    const autoRevealRelated = userWantsRelatedProducts(message);

    addChatMessage({ role: 'user', content: message });
    setInput('');
    setLoading(true);

    try {
      const history = chatHistory.slice(-8);
      const { data } = await api.chat({
        message,
        history,
        language,
        product_id: activeProductId || null,
        context_product_ids: contextProductIds.slice(0, 5),
      });
      addChatMessage({ role: 'assistant', content: data.answer, sources: data.sources });

      const hasRelated = filterRelatedSources(data.sources, activeProductId).length > 0;
      if (autoRevealRelated && hasRelated) {
        setRevealedRelated((prev) => new Set(prev).add(assistantIndex));
      }
    } catch {
      addChatMessage({
        role: 'assistant',
        content: 'Sorry, I could not process your request. Please try again.',
      });
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendMessage();
  };

  const suggestions = productName
    ? SUGGESTIONS.product(productName)
    : SUGGESTIONS.default;

  return (
    <div className={`flex flex-col ${compact ? 'h-[400px]' : 'h-[600px]'}`}>
      {activeProductId && productName && (
        <div className="mb-3 flex items-center gap-2 text-xs bg-accent/10 border border-accent/30 rounded-lg px-3 py-2">
          <span className="text-accent-light font-medium">Asking about:</span>
          <span className="text-gray-200 truncate">{productName}</span>
          {!productIdProp && (
            <Link to={`/products/${activeProductId}`} className="ml-auto text-accent-light hover:underline shrink-0">
              View product
            </Link>
          )}
        </div>
      )}

      <div className="flex-1 overflow-y-auto space-y-4 mb-4 pr-2">
        {chatHistory.length === 0 && (
          <div className="text-center text-gray-500 py-6">
            <p className="text-lg mb-2">🎸 Ask me anything about instruments</p>
            <p className="text-sm mb-4">
              {productName
                ? `I know about ${productName} and can compare it with other products in our store.`
                : 'Try asking about specs, prices, comparisons, or recommendations.'}
            </p>
            <div className="flex flex-wrap justify-center gap-2">
              {suggestions.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => sendMessage(prompt)}
                  className="text-xs px-3 py-1.5 rounded-full bg-surface-elevated border border-surface-border hover:border-accent/50 text-gray-300"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        )}
        {chatHistory.map((msg, i) => {
          const relatedSources = filterRelatedSources(msg.sources, activeProductId);
          const hasRelated = msg.role === 'assistant' && relatedSources.length > 0;
          const showCards = hasRelated && revealedRelated.has(i);

          return (
            <div
              key={i}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[85%] rounded-xl px-4 py-3 text-sm ${
                  msg.role === 'user'
                    ? 'bg-accent text-white'
                    : 'bg-surface-elevated border border-surface-border text-gray-200'
                }`}
              >
                <p className="whitespace-pre-wrap">{msg.content}</p>
                {hasRelated && showCards && (
                  <RelatedProductCards sources={msg.sources} excludeProductId={activeProductId} />
                )}
                {hasRelated && !showCards && (
                  <RelatedProductsPrompt onShow={() => revealRelated(i)} />
                )}
              </div>
            </div>
          );
        })}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-surface-elevated rounded-xl px-4 py-3 text-sm text-gray-400 animate-pulse">
              Thinking...
            </div>
          </div>
        )}
      </div>

      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={
            productName
              ? `Ask about ${productName} or compare with others...`
              : t('assistant.placeholder')
          }
          className="input-field flex-1"
          disabled={loading}
        />
        <VoiceSearch onResult={(text) => sendMessage(text)} />
        <button type="submit" disabled={loading} className="btn-primary">
          {t('assistant.send')}
        </button>
      </form>
    </div>
  );
}
