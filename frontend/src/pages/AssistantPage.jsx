import { useTranslation } from 'react-i18next';
import ChatWidget from '../components/chat/ChatWidget';
import RecommendForm from '../components/recommend/RecommendForm';
import { useStore } from '../store/useStore';

export default function AssistantPage() {
  const { t } = useTranslation();
  const { clearChat } = useStore();

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="font-display text-4xl font-bold gradient-text">{t('assistant.title')}</h1>
          <p className="text-gray-400 mt-2">
            Powered by RAG — retrieves product knowledge from Qdrant vector database
          </p>
        </div>
        <button onClick={clearChat} className="btn-secondary text-sm">
          Clear Chat
        </button>
      </div>

      <div className="grid lg:grid-cols-2 gap-8">
        <div className="card">
          <ChatWidget />
        </div>

        <div>
          <h2 className="font-display text-xl font-semibold mb-4">Personalized Recommendations</h2>
          <RecommendForm />
        </div>
      </div>
    </div>
  );
}
