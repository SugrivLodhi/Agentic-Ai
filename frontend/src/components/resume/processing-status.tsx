import React from 'react';
import { Check, Loader2, Clock } from 'lucide-react';
import { cn } from '@/lib/utils';
import type { ResumeStatus } from '@/types';

interface ProcessingStatusProps {
  status: ResumeStatus;
  className?: string;
}

const steps: { key: ResumeStatus; label: string; description: string }[] = [
  { key: 'pending', label: 'Uploaded', description: 'File received and queued' },
  { key: 'processing', label: 'Parsing', description: 'Extracting text and data' },
  { key: 'completed', label: 'Embedding', description: 'Generating AI vectors' },
  { key: 'completed', label: 'Complete', description: 'Ready for AI search' },
];

const statusToStep: Record<ResumeStatus, number> = {
  pending: 0,
  processing: 1,
  completed: 3,
  failed: -1,
};

export function ProcessingStatus({ status, className }: ProcessingStatusProps) {
  const currentStep = statusToStep[status];

  if (status === 'failed') {
    return (
      <div className={cn('flex items-center gap-2 text-destructive', className)}>
        <div className="h-2 w-2 rounded-full bg-destructive" />
        <span className="text-sm font-medium">Processing failed</span>
      </div>
    );
  }

  return (
    <div className={cn('flex items-center gap-2', className)}>
      {steps.map((step, index) => {
        const isCompleted = currentStep > index;
        const isActive = currentStep === index;

        return (
          <React.Fragment key={`${step.key}-${index}`}>
            <div className="flex flex-col items-center gap-1">
              <div
                className={cn(
                  'flex h-7 w-7 items-center justify-center rounded-full text-xs font-medium transition-colors',
                  isCompleted
                    ? 'bg-green-500 text-white'
                    : isActive
                      ? 'bg-primary text-primary-foreground'
                      : 'bg-muted text-muted-foreground',
                )}
              >
                {isCompleted ? (
                  <Check className="h-4 w-4" />
                ) : isActive ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Clock className="h-3 w-3" />
                )}
              </div>
              <span className={cn('text-xs', isActive ? 'font-medium text-primary' : 'text-muted-foreground')}>
                {step.label}
              </span>
            </div>
            {index < steps.length - 1 && (
              <div
                className={cn(
                  'flex-1 h-0.5 mb-4',
                  isCompleted ? 'bg-green-500' : 'bg-muted',
                )}
              />
            )}
          </React.Fragment>
        );
      })}
    </div>
  );
}
