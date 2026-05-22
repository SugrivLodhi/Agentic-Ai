import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { api } from '../api/client';
import ChatWidget from '../components/chat/ChatWidget';
import RecommendForm from '../components/recommend/RecommendForm';
import { useStore } from '../store/useStore';

export default function AssistantPage() {
  const { t } = useTranslation();
  const [searchParams] = useSearchParams();
  const { clearChat, chatProductId, setChatProductId } = useStore();
  const [productName, setProductName] = useState(null);

  const productParam = searchParams.get('product');
  const activeProductId = productParam ? Number(productParam) : chatProductId;

  useEffect(() => {
    if (productParam) {
      setChatProductId(Number(productParam));
    }
  }, [productParam, setChatProductId]);

  useEffect(() => {
    if (!activeProductId) {
      setProductName(null);
      return;
    }
    api
      .getProduct(activeProductId)
      .then(({ data }) => setProductName(data.name))
      .catch(() => setProductName(null));
  }, [activeProductId]);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="font-display text-4xl font-bold gradient-text">{t('assistant.title')}</h1>
          <p className="text-gray-400 mt-2">
            Ask about any product, compare options, or get personalized recommendations
          </p>
        </div>
        <button onClick={clearChat} className="btn-secondary text-sm">
          Clear Chat
        </button>
      </div>

      <div className="grid lg:grid-cols-2 gap-8">
        <div className="card">
          <ChatWidget productId={activeProductId} productName={productName} />
        </div>

        <div>
          <h2 className="font-display text-xl font-semibold mb-4">Personalized Recommendations</h2>
          <RecommendForm />
        </div>
      </div>
    </div>
  );
}
