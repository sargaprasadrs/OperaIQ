'use client';

import React, { useState } from 'react';
import { Upload, AlertCircle, CheckCircle, Clock } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { UploadZone, FilePreview } from '@/components/upload-zone';
import { StatCard } from '@/components/dashboard-components';
import { documentService } from '@/services/api';

export default function UploadPage() {
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<{ [key: string]: number }>({});
  const [uploadedDocs, setUploadedDocs] = useState<any[]>([]);
  const [error, setError] = useState<string | null>(null);

  const handleFilesSelected = (files: File[]) => {
    setSelectedFiles((prev) => [...prev, ...files]);
    setError(null);
  };

  const handleRemoveFile = (index: number) => {
    setSelectedFiles((prev) => prev.filter((_, i) => i !== index));
  };

  const handleUpload = async () => {
    if (selectedFiles.length === 0) {
      setError('Please select at least one file');
      return;
    }

    try {
      setUploading(true);
      setError(null);

      if (selectedFiles.length === 1) {
        const result = await documentService.uploadDocument(selectedFiles[0]);
        setUploadedDocs((prev) => [...prev, result]);
      } else {
        const result = await documentService.batchUpload(selectedFiles);
        setUploadedDocs((prev) => [...prev, ...result]);
      }

      setSelectedFiles([]);
      setUploadProgress({});
    } catch (err: any) {
      setError(err.message || 'Failed to upload documents');
    } finally {
      setUploading(false);
    }
  };

  const stats = {
    totalUploads: 247,
    thisSession: uploadedDocs.length,
    processingNow: uploadedDocs.filter((d) => d.status === 'processing').length,
    completedToday: 34,
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Document Upload</h1>
        <p className="text-gray-600 mt-1">Upload manufacturing operational documents for AI processing</p>
      </div>

      {/* Upload Stats */}
      <div className="grid grid-cols-4 gap-4">
        <StatCard label="Total Uploads" value={stats.totalUploads} />
        <StatCard label="This Session" value={stats.thisSession} />
        <StatCard label="Processing Now" value={stats.processingNow} />
        <StatCard label="Completed Today" value={stats.completedToday} />
      </div>

      {/* Main Upload Area */}
      <Card>
        <CardHeader>
          <CardTitle>Upload Documents</CardTitle>
          <CardDescription>PDF, images (PNG, JPG, GIF) supported. Max 50MB per file.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <UploadZone onFilesSelected={handleFilesSelected} isLoading={uploading} />

          {error && (
            <div className="flex items-center space-x-2 rounded-lg bg-red-50 p-4">
              <AlertCircle className="w-5 h-5 text-red-600" />
              <p className="text-sm text-red-700">{error}</p>
            </div>
          )}

          {/* Selected Files */}
          {selectedFiles.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-gray-900 mb-3">
                Selected Files ({selectedFiles.length})
              </h3>
              <div className="space-y-2">
                {selectedFiles.map((file, index) => (
                  <FilePreview
                    key={`${file.name}-${index}`}
                    file={file}
                    onRemove={() => handleRemoveFile(index)}
                  />
                ))}
              </div>
            </div>
          )}

          {/* Upload Action */}
          <div className="flex gap-3">
            <Button
              size="lg"
              onClick={handleUpload}
              disabled={uploading || selectedFiles.length === 0}
            >
              {uploading ? 'Uploading...' : `Upload ${selectedFiles.length} File${selectedFiles.length !== 1 ? 's' : ''}`}
            </Button>
            {selectedFiles.length > 0 && (
              <Button
                size="lg"
                variant="outline"
                onClick={() => setSelectedFiles([])}
                disabled={uploading}
              >
                Clear All
              </Button>
            )}
          </div>

          {/* Upload Info */}
          <div className="rounded-lg bg-blue-50 p-4">
            <p className="text-xs font-semibold text-blue-900 mb-1">AUTOMATIC PROCESSING</p>
            <p className="text-sm text-blue-700">
              After upload, documents will automatically be processed through OCR, AI extraction, validation, and confidence scoring.
            </p>
          </div>
        </CardContent>
      </Card>

      {/* Uploaded Documents */}
      {uploadedDocs.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Upload History (This Session)</CardTitle>
            <CardDescription>{uploadedDocs.length} document(s) uploaded</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {uploadedDocs.map((doc) => (
                <div key={doc.id} className="flex items-center justify-between rounded-lg border border-gray-200 p-4">
                  <div className="flex items-center space-x-4">
                    <div>
                      {doc.status === 'processing' && (
                        <Clock className="w-6 h-6 text-blue-600 animate-spin" />
                      )}
                      {doc.status === 'needs_review' && (
                        <AlertCircle className="w-6 h-6 text-yellow-600" />
                      )}
                      {doc.status === 'approved' && (
                        <CheckCircle className="w-6 h-6 text-green-600" />
                      )}
                    </div>
                    <div>
                      <p className="font-medium text-gray-900">{doc.filename}</p>
                      <p className="text-xs text-gray-600">
                        {doc.upload_timestamp && new Date(doc.upload_timestamp).toLocaleTimeString()}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-4">
                    <span className={`text-xs font-medium px-2.5 py-1 rounded ${
                      doc.status === 'processing' ? 'bg-blue-100 text-blue-800' :
                      doc.status === 'needs_review' ? 'bg-yellow-100 text-yellow-800' :
                      'bg-green-100 text-green-800'
                    }`}>
                      {doc.status === 'processing' ? 'Processing' :
                       doc.status === 'needs_review' ? 'Needs Review' :
                       'Approved'}
                    </span>
                    <a href={`/review/${doc.id}`} className="text-blue-600 hover:text-blue-700 text-sm font-medium">
                      View
                    </a>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Recent Uploads Tips */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Supported Document Formats</CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="space-y-2 text-sm text-gray-700">
            <li className="flex items-start space-x-2">
              <span className="text-blue-600 font-bold mt-0.5">•</span>
              <span><strong>PDF</strong> - Scanned documents, reports, forms</span>
            </li>
            <li className="flex items-start space-x-2">
              <span className="text-blue-600 font-bold mt-0.5">•</span>
              <span><strong>PNG/JPG/GIF</strong> - Photos of handwritten logs, digital documents</span>
            </li>
            <li className="flex items-start space-x-2">
              <span className="text-blue-600 font-bold mt-0.5">•</span>
              <span>Batch upload multiple files at once</span>
            </li>
            <li className="flex items-start space-x-2">
              <span className="text-blue-600 font-bold mt-0.5">•</span>
              <span>Processing typically completes within 30-60 seconds per document</span>
            </li>
          </ul>
        </CardContent>
      </Card>
    </div>
  );
}
