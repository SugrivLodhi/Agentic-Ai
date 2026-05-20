'use client';

import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, X, CheckCircle, AlertCircle, Loader2 } from 'lucide-react';
import { cn, formatFileSize } from '@/lib/utils';
import { FILE_UPLOAD_CONFIG } from '@/lib/constants';
import { Progress } from '@/components/ui/progress';
import { Button } from '@/components/ui/button';

interface FileUploadState {
  file: File;
  status: 'pending' | 'uploading' | 'success' | 'error';
  progress: number;
  error?: string;
}

interface UploadDropzoneProps {
  jobId: string;
  onUpload: (file: File, jobId: string, onProgress: (p: number) => void) => Promise<void>;
}

export function UploadDropzone({ jobId, onUpload }: UploadDropzoneProps) {
  const [files, setFiles] = useState<FileUploadState[]>([]);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const newFiles = acceptedFiles.map((file) => ({
      file,
      status: 'pending' as const,
      progress: 0,
    }));
    setFiles((prev) => [...prev, ...newFiles]);
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: FILE_UPLOAD_CONFIG.acceptedTypes,
    maxSize: FILE_UPLOAD_CONFIG.maxSize,
    maxFiles: FILE_UPLOAD_CONFIG.maxFiles,
    onDropRejected: (rejections) => {
      rejections.forEach((r) => {
        console.error('Rejected:', r.file.name, r.errors);
      });
    },
  });

  const uploadFile = async (index: number) => {
    const item = files[index];
    if (!item || item.status !== 'pending') return;

    setFiles((prev) =>
      prev.map((f, i) => (i === index ? { ...f, status: 'uploading' } : f)),
    );

    try {
      await onUpload(item.file, jobId, (progress) => {
        setFiles((prev) =>
          prev.map((f, i) => (i === index ? { ...f, progress } : f)),
        );
      });
      setFiles((prev) =>
        prev.map((f, i) => (i === index ? { ...f, status: 'success', progress: 100 } : f)),
      );
    } catch (err) {
      setFiles((prev) =>
        prev.map((f, i) =>
          i === index
            ? { ...f, status: 'error', error: err instanceof Error ? err.message : 'Upload failed' }
            : f,
        ),
      );
    }
  };

  const removeFile = (index: number) => {
    setFiles((prev) => prev.filter((_, i) => i !== index));
  };

  const uploadAll = () => {
    files.forEach((f, i) => {
      if (f.status === 'pending') {
        void uploadFile(i);
      }
    });
  };

  const pendingCount = files.filter((f) => f.status === 'pending').length;

  return (
    <div className="space-y-4">
      <div
        {...getRootProps()}
        className={cn(
          'flex flex-col items-center justify-center rounded-xl border-2 border-dashed p-12 transition-colors cursor-pointer',
          isDragActive
            ? 'border-primary bg-primary/5'
            : 'border-muted-foreground/25 hover:border-primary/50 hover:bg-muted/50',
        )}
      >
        <input {...getInputProps()} />
        <Upload className={cn('h-10 w-10 mb-4', isDragActive ? 'text-primary' : 'text-muted-foreground')} />
        <p className="text-base font-medium">
          {isDragActive ? 'Drop files here...' : 'Drag & drop resumes here'}
        </p>
        <p className="text-sm text-muted-foreground mt-1">
          or click to browse — PDF, DOCX up to 10MB each
        </p>
      </div>

      {files.length > 0 && (
        <div className="space-y-3">
          {files.map((item, index) => (
            <div key={index} className="flex items-center gap-3 rounded-lg border p-3">
              <FileText className="h-5 w-5 shrink-0 text-muted-foreground" />
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between gap-2">
                  <p className="text-sm font-medium truncate">{item.file.name}</p>
                  <span className="text-xs text-muted-foreground shrink-0">
                    {formatFileSize(item.file.size)}
                  </span>
                </div>
                {item.status === 'uploading' && (
                  <Progress value={item.progress} className="h-1.5 mt-1.5" />
                )}
                {item.status === 'error' && (
                  <p className="text-xs text-destructive mt-1">{item.error}</p>
                )}
              </div>
              <div className="shrink-0">
                {item.status === 'pending' && (
                  <Button variant="ghost" size="icon" className="h-7 w-7" onClick={() => removeFile(index)}>
                    <X className="h-4 w-4" />
                  </Button>
                )}
                {item.status === 'uploading' && <Loader2 className="h-5 w-5 animate-spin text-primary" />}
                {item.status === 'success' && <CheckCircle className="h-5 w-5 text-green-500" />}
                {item.status === 'error' && (
                  <AlertCircle className="h-5 w-5 text-destructive cursor-pointer" onClick={() => uploadFile(index)} />
                )}
              </div>
            </div>
          ))}

          {pendingCount > 0 && (
            <Button onClick={uploadAll} className="w-full">
              <Upload className="mr-2 h-4 w-4" />
              Upload {pendingCount} file{pendingCount > 1 ? 's' : ''}
            </Button>
          )}
        </div>
      )}
    </div>
  );
}
