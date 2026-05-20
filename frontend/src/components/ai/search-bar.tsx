'use client';

import React, { useState } from 'react';
import { Search, Loader2 } from 'lucide-react';
import { cn } from '@/lib/utils';
import { Button } from '@/components/ui/button';

const EXAMPLE_QUERIES = [
  'Python developers with 5+ years and machine learning experience',
  'React frontend engineers with TypeScript and team lead experience',
  'DevOps engineers with Kubernetes and AWS certifications',
  'Product managers with B2B SaaS background',
  'Data scientists with NLP and LLM experience',
];

interface AISearchBarProps {
  onSearch: (query: string) => void;
  isLoading?: boolean;
  className?: string;
}

export function AISearchBar({ onSearch, isLoading, className }: AISearchBarProps) {
  const [query, setQuery] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onSearch(query.trim());
    }
  };

  return (
    <div className={cn('space-y-4', className)}>
      <form onSubmit={handleSubmit} className="relative">
        <Search className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder='Find Python developers with 5+ years of experience...'
          className="w-full rounded-xl border bg-background px-12 py-4 text-base shadow-sm focus:outline-none focus:ring-2 focus:ring-primary pr-32"
        />
        <Button
          type="submit"
          disabled={!query.trim() || isLoading}
          className="absolute right-2 top-1/2 -translate-y-1/2"
        >
          {isLoading ? (
            <Loader2 className="h-4 w-4 animate-spin mr-2" />
          ) : (
            <Search className="h-4 w-4 mr-2" />
          )}
          Search
        </Button>
      </form>

      <div className="flex flex-wrap gap-2">
        <span className="text-xs text-muted-foreground self-center">Try:</span>
        {EXAMPLE_QUERIES.map((q) => (
          <button
            key={q}
            type="button"
            onClick={() => {
              setQuery(q);
              onSearch(q);
            }}
            className="inline-flex items-center rounded-full border px-3 py-1 text-xs hover:bg-accent transition-colors"
          >
            {q.length > 45 ? `${q.slice(0, 45)}...` : q}
          </button>
        ))}
      </div>
    </div>
  );
}
