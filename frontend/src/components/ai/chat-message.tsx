import React from 'react';
import { Bot } from 'lucide-react';
import { cn, formatDate } from '@/lib/utils';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import type { ChatMessage as ChatMessageType } from '@/types';

interface ChatMessageProps {
  message: ChatMessageType;
  isStreaming?: boolean;
}

export function ChatMessage({ message, isStreaming }: ChatMessageProps) {
  const isUser = message.role === 'user';

  return (
    <div className={cn('flex gap-3', isUser && 'flex-row-reverse')}>
      {!isUser && (
        <Avatar className="h-8 w-8 shrink-0 mt-1">
          <AvatarFallback className="bg-primary text-primary-foreground">
            <Bot className="h-4 w-4" />
          </AvatarFallback>
        </Avatar>
      )}

      <div className={cn('max-w-[75%] space-y-1', isUser && 'items-end flex flex-col')}>
        <div
          className={cn(
            'rounded-2xl px-4 py-3 text-sm',
            isUser
              ? 'bg-primary text-primary-foreground rounded-tr-sm'
              : 'bg-muted text-foreground rounded-tl-sm',
          )}
        >
          <p className="leading-relaxed whitespace-pre-wrap">{message.content}</p>
          {isStreaming && (
            <span className="inline-flex gap-0.5 ml-1">
              <span className="h-1.5 w-1.5 rounded-full bg-current animate-bounce [animation-delay:-0.3s]" />
              <span className="h-1.5 w-1.5 rounded-full bg-current animate-bounce [animation-delay:-0.15s]" />
              <span className="h-1.5 w-1.5 rounded-full bg-current animate-bounce" />
            </span>
          )}
        </div>

        {message.sources && message.sources.length > 0 && (
          <div className="flex flex-wrap gap-1.5 px-1">
            {message.sources.map((source) => (
              <a
                key={source.candidate_id}
                href={`/candidates/${source.candidate_id}`}
                className="inline-flex items-center rounded-full bg-secondary border px-2.5 py-0.5 text-xs hover:bg-accent transition-colors"
              >
                {source.candidate_name}
                <span className="ml-1 text-muted-foreground">
                  {Math.round(source.relevance * 100)}%
                </span>
              </a>
            ))}
          </div>
        )}

        <time className="text-[10px] text-muted-foreground px-1">
          {formatDate(message.timestamp, 'HH:mm')}
        </time>
      </div>
    </div>
  );
}
