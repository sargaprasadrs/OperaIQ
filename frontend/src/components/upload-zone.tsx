'use client';

import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Cloud, File, AlertCircle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription } from '@/components/ui/alert';

interface UploadZoneProps {
  onFilesSelected: (files: File[]) => void;
  isLoading?: boolean;
  acceptedFileTypes?: string[];
}

export function UploadZone({ onFilesSelected, isLoading = false, acceptedFileTypes = ['image/*', 'application/pdf'] }: UploadZoneProps) {
  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      onFilesSelected(acceptedFiles);
    },
    [onFilesSelected]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif'],
      'application/pdf': ['.pdf'],
    },
  });

  return (
    <div
      {...getRootProps()}
      className={`rounded-lg border-2 border-dashed p-12 text-center transition-colors cursor-pointer ${
        isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300 bg-gray-50 hover:border-gray-400 hover:bg-gray-100'
      } ${isLoading ? 'opacity-50 cursor-not-allowed' : ''}`}
    >
      <input {...getInputProps()} />
      <Cloud className={`w-12 h-12 mx-auto mb-3 ${isDragActive ? 'text-blue-600' : 'text-gray-400'}`} />
      <h3 className="text-lg font-semibold text-gray-900 mb-1">Upload Manufacturing Documents</h3>
      <p className="text-sm text-gray-600 mb-4">
        Drag & drop your documents here, or click to select files
      </p>
      <p className="text-xs text-gray-500 mb-4">Supported formats: PDF, PNG, JPG, JPEG, GIF</p>
      <Button disabled={isLoading} size="sm">
        {isLoading ? 'Processing...' : 'Select Files'}
      </Button>
    </div>
  );
}

interface FilePreviewProps {
  file: File;
  onRemove?: () => void;
}

export function FilePreview({ file, onRemove }: FilePreviewProps) {
  const isImage = file.type.startsWith('image/');
  const isPdf = file.type === 'application/pdf';

  return (
    <div className="flex items-center space-x-3 rounded-lg border border-gray-200 bg-white p-3">
      <div className="flex-shrink-0">
        {isImage ? (
          <div className="w-10 h-10 bg-gradient-to-br from-blue-400 to-purple-600 rounded flex items-center justify-center">
            <span className="text-white text-xs font-bold">IMG</span>
          </div>
        ) : isPdf ? (
          <div className="w-10 h-10 bg-red-100 rounded flex items-center justify-center">
            <File className="w-5 h-5 text-red-600" />
          </div>
        ) : (
          <File className="w-6 h-6 text-gray-400" />
        )}
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium text-gray-900 truncate">{file.name}</p>
        <p className="text-xs text-gray-500">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
      </div>
      {onRemove && (
        <button
          onClick={onRemove}
          className="flex-shrink-0 text-gray-400 hover:text-gray-600 transition-colors"
        >
          ×
        </button>
      )}
    </div>
  );
}
