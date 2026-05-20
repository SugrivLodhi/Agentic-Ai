'use client';

import React from 'react';
import { Search } from 'lucide-react';
import { Input } from '@/components/ui/input';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { CANDIDATE_STATUS_OPTIONS } from '@/lib/constants';
import type { CandidateFilters, CandidateStatus } from '@/types';

interface CandidateFiltersProps {
  filters: CandidateFilters;
  onChange: (filters: CandidateFilters) => void;
}

export function CandidateFiltersBar({ filters, onChange }: CandidateFiltersProps) {
  return (
    <div className="flex flex-wrap gap-3">
      <div className="relative flex-1 min-w-[200px]">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
        <Input
          placeholder="Search candidates..."
          className="pl-9"
          value={filters.search ?? ''}
          onChange={(e) => onChange({ ...filters, search: e.target.value })}
        />
      </div>

      <Select
        value={filters.status?.[0] ?? 'all'}
        onValueChange={(v) =>
          onChange({
            ...filters,
            status: v === 'all' ? undefined : [v as CandidateStatus],
          })
        }
      >
        <SelectTrigger className="w-[160px]">
          <SelectValue placeholder="Status" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">All Statuses</SelectItem>
          {CANDIDATE_STATUS_OPTIONS.map((opt) => (
            <SelectItem key={opt.value} value={opt.value}>
              {opt.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <Select
        value={
          filters.score_min !== undefined
            ? `${filters.score_min}-${filters.score_max}`
            : 'all'
        }
        onValueChange={(v) => {
          if (v === 'all') {
            onChange({ ...filters, score_min: undefined, score_max: undefined });
          } else {
            const [min, max] = v.split('-').map(Number);
            onChange({ ...filters, score_min: min, score_max: max });
          }
        }}
      >
        <SelectTrigger className="w-[160px]">
          <SelectValue placeholder="AI Score" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="all">All Scores</SelectItem>
          <SelectItem value="70-100">High (70-100)</SelectItem>
          <SelectItem value="40-69">Medium (40-69)</SelectItem>
          <SelectItem value="0-39">Low (0-39)</SelectItem>
        </SelectContent>
      </Select>
    </div>
  );
}
