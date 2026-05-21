import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { api } from '../../api/client';
import { useStore } from '../../store/useStore';
import VoiceSearch from '../search/VoiceSearch';

export default function ChatWidget({ compact = false }) {
  const { t } = useTranslation();
  const { language, chatHistory, addChatMessage } = useStore();
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const sendMessage = async (text) => {
    const message = text || input;
    if (!message.trim()) return;

    addChatMessage({ role: 'user', content: message });
    setInput('');
    setLoading(true);

    try {
      const history = chatHistory.slice(-6);
      const { data } = await api.chat({
        message,
        history,
        language,
      });
      addChatMessage({ role: 'assistant', content: data.answer, sources: data.sources });
    } catch (err) {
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

  return (
    <div className={`flex flex-col ${compact ? 'h-[400px]' : 'h-[600px]'}`}>
      <div className="flex-1 overflow-y-auto space-y-4 mb-4 pr-2">
        {chatHistory.length === 0 && (
          <div className="text-center text-gray-500 py-8">
            <p className="text-lg mb-2">🎸 Ask me anything about instruments</p>
            <p className="text-sm">Try: "Best guitar for beginners?" or "Keyboard under ₹30000"</p>
          </div>
        )}
        {chatHistory.map((msg, i) => (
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
              {msg.sources?.length > 0 && (
                <div className="mt-2 pt-2 border-t border-surface-border text-xs text-gray-400">
                  Sources: {msg.sources.map((s) => s.product_name).join(', ')}
                </div>
              )}
            </div>
          </div>
        ))}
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
          placeholder={t('assistant.placeholder')}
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
