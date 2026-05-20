'use client';

import React, { useRef, useEffect, useState } from 'react';
import { Bot, MessageSquare } from 'lucide-react';
import { useUIStore } from '@/store/ui-store';
import { useAuthStore } from '@/store/auth-store';
import { useJobs } from '@/hooks/use-jobs';
import { useChatWithAI } from '@/hooks/use-ai';
import { PageHeader } from '@/components/layout/page-header';
import { ChatMessage } from '@/components/ai/chat-message';
import { ChatInput } from '@/components/ai/chat-input';
import { ScrollArea } from '@/components/ui/scroll-area';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Label } from '@/components/ui/label';
import { generateId } from '@/lib/utils';
import type { ChatMessage as ChatMessageType } from '@/types';

const SUGGESTED_PROMPTS = [
  'Who are the top 5 candidates for the backend engineer role?',
  'Which candidates have Python and machine learning experience?',
  'Compare the experience levels of shortlisted candidates',
  'Who has the strongest React skills among all candidates?',
];

export default function ChatPage() {
  const { activeOrganizationId } = useUIStore();
  const { user } = useAuthStore();
  const orgId = activeOrganizationId ?? '';

  const [messages, setMessages] = useState<ChatMessageType[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [selectedJobId, setSelectedJobId] = useState<string>('all');

  const { data: jobsData } = useJobs(orgId);
  const { streamChat } = useChatWithAI(orgId);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const streamingMessageId = useRef<string | null>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async (content: string) => {
    const userMsg: ChatMessageType = {
      id: generateId(),
      role: 'user',
      content,
      timestamp: new Date().toISOString(),
    };

    const aiMsgId = generateId();
    streamingMessageId.current = aiMsgId;

    setMessages((prev) => [
      ...prev,
      userMsg,
      { id: aiMsgId, role: 'assistant', content: '', timestamp: new Date().toISOString() },
    ]);
    setIsStreaming(true);

    const history = messages.map((m) => ({ role: m.role, content: m.content }));
    history.push({ role: 'user', content });

    await streamChat(
      content,
      selectedJobId !== 'all' ? selectedJobId : undefined,
      history,
      (chunk) => {
        setMessages((prev) =>
          prev.map((m) =>
            m.id === aiMsgId ? { ...m, content: m.content + chunk } : m,
          ),
        );
      },
      () => {
        setIsStreaming(false);
        streamingMessageId.current = null;
      },
      (err) => {
        setIsStreaming(false);
        setMessages((prev) =>
          prev.map((m) =>
            m.id === aiMsgId
              ? { ...m, content: `Error: ${err}` }
              : m,
          ),
        );
      },
    );
  };

  return (
    <div className="flex flex-col h-[calc(100vh-10rem)] max-w-4xl mx-auto">
      <PageHeader
        title="AI Recruiter Assistant"
        description="Ask anything about your candidates, jobs, and recruitment pipeline."
        className="shrink-0"
      />

      <div className="flex items-center gap-3 mb-4 shrink-0">
        <Label className="text-sm">Context:</Label>
        <Select value={selectedJobId} onValueChange={setSelectedJobId}>
          <SelectTrigger className="w-[220px]">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Candidates</SelectItem>
            {jobsData?.items?.map((job) => (
              <SelectItem key={job.id} value={job.id}>{job.title}</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="flex-1 overflow-hidden rounded-xl border bg-card">
        <ScrollArea className="h-full p-6">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full py-16 text-center">
              <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-primary/10 mb-4">
                <Bot className="h-8 w-8 text-primary" />
              </div>
              <h3 className="text-lg font-semibold mb-2">How can I help you today?</h3>
              <p className="text-sm text-muted-foreground mb-8 max-w-sm">
                Ask me about candidates, skills, experience, or anything about your recruitment pipeline.
              </p>
              <div className="grid gap-2 w-full max-w-lg">
                {SUGGESTED_PROMPTS.map((prompt) => (
                  <button
                    key={prompt}
                    onClick={() => handleSend(prompt)}
                    className="text-left rounded-lg border p-3 text-sm hover:bg-accent transition-colors"
                  >
                    <MessageSquare className="inline mr-2 h-3.5 w-3.5 text-muted-foreground" />
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="space-y-6">
              {messages.map((msg) => (
                <ChatMessage
                  key={msg.id}
                  message={msg}
                  isStreaming={isStreaming && msg.id === streamingMessageId.current}
                />
              ))}
              <div ref={messagesEndRef} />
            </div>
          )}
        </ScrollArea>
      </div>

      <div className="mt-4 shrink-0">
        <ChatInput
          onSend={handleSend}
          disabled={isStreaming}
          placeholder="Ask about candidates, skills, or your pipeline..."
        />
        <p className="text-xs text-muted-foreground text-center mt-2">
          AI responses are based on your candidate profiles. Press Enter to send, Shift+Enter for newline.
        </p>
      </div>
    </div>
  );
}
