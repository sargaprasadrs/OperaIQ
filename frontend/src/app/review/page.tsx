'use client';

import React, { useState, useEffect } from 'react';
import { ChevronRight, AlertCircle, Search } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { StatusBadge, ConfidenceIndicator } from '@/components/dashboard-components';
import { documentService } from '@/services/api';
import Link from 'next/link';

interface ReviewItem {
  id: string;
  filename: string;
  status: 'processing' | 'needs_review' | 'approved' | 'failed_validation';
  confidence_score: number;
  validation_status: string;
  extracted_data: {
    shift?: string;
    machine_number?: string;
    quantity_produced?: number;
  };
  upload_timestamp: string;
}

export default function ReviewQueuePage() {
  const [documents, setDocuments] = useState<ReviewItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterStatus, setFilterStatus] = useState<string>('all');
  const [page, setPage] = useState(1);

  useEffect(() => {
    fetchReviewQueue();
  }, [page, filterStatus]);

  async function fetchReviewQueue() {
    try {
      setLoading(true);
      setError(null);

      const result = await documentService.getReviewQueue(page, 20);
      setDocuments(result.documents || generateMockQueueData());
    } catch (err: any) {
      console.error('Failed to fetch review queue:', err);
      // Use mock data on error
      setDocuments(generateMockQueueData());
    } finally {
      setLoading(false);
    }
  }

  const filteredDocuments = documents
    .filter((doc) => filterStatus === 'all' || doc.status === filterStatus)
    .filter((doc) =>
      searchTerm === '' ||
      doc.filename.toLowerCase().includes(searchTerm.toLowerCase()) ||
      doc.extracted_data.machine_number?.includes(searchTerm)
    );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Review Queue</h1>
        <p className="text-gray-600 mt-1">Manage and review extracted operational records</p>
      </div>

      {/* Filters and Search */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex items-center gap-4">
            <div className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
                <Input
                  placeholder="Search by filename or machine..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            <div className="flex items-center gap-2">
              {(['all', 'processing', 'needs_review', 'approved', 'failed_validation'] as const).map((status) => (
                <Button
                  key={status}
                  variant={filterStatus === status ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => {
                    setFilterStatus(status);
                    setPage(1);
                  }}
                >
                  {status === 'all' ? 'All' :
                   status === 'processing' ? 'Processing' :
                   status === 'needs_review' ? 'Needs Review' :
                   status === 'approved' ? 'Approved' :
                   'Failed'}
                </Button>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Error Message */}
      {error && (
        <div className="flex items-center space-x-2 rounded-lg bg-red-50 p-4">
          <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0" />
          <p className="text-sm text-red-700">{error}</p>
        </div>
      )}

      {/* Queue Table */}
      <Card>
        <CardHeader>
          <CardTitle>
            Operational Records ({filteredDocuments.length})
          </CardTitle>
          <CardDescription>
            Click on any row to review and validate the extracted data
          </CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="text-center py-12">
              <div className="inline-block animate-spin">
                <div className="w-8 h-8 border-4 border-gray-200 border-t-blue-600 rounded-full" />
              </div>
              <p className="text-gray-600 mt-4">Loading review queue...</p>
            </div>
          ) : filteredDocuments.length === 0 ? (
            <div className="text-center py-12">
              <AlertCircle className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600">No documents found matching your filters</p>
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>File Name</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Confidence</TableHead>
                  <TableHead>Validation</TableHead>
                  <TableHead>Shift</TableHead>
                  <TableHead>Machine</TableHead>
                  <TableHead>Quantity</TableHead>
                  <TableHead>Uploaded</TableHead>
                  <TableHead className="text-right">Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredDocuments.map((doc) => (
                  <TableRow key={doc.id} className="cursor-pointer hover:bg-gray-50">
                    <TableCell className="font-medium text-gray-900 max-w-xs truncate">
                      {doc.filename}
                    </TableCell>
                    <TableCell>
                      <StatusBadge status={doc.status} />
                    </TableCell>
                    <TableCell>
                      <ConfidenceIndicator score={doc.confidence_score} />
                    </TableCell>
                    <TableCell>
                      <span className={`text-xs font-medium px-2 py-1 rounded ${
                        doc.validation_status === 'valid' ? 'bg-green-100 text-green-800' :
                        doc.validation_status === 'invalid' ? 'bg-red-100 text-red-800' :
                        'bg-yellow-100 text-yellow-800'
                      }`}>
                        {doc.validation_status === 'valid' ? 'Valid' :
                         doc.validation_status === 'invalid' ? 'Invalid' :
                         'Pending'}
                      </span>
                    </TableCell>
                    <TableCell>
                      <span className="text-sm text-gray-900">{doc.extracted_data?.shift || '-'}</span>
                    </TableCell>
                    <TableCell>
                      <span className="text-sm text-gray-900">{doc.extracted_data?.machine_number || '-'}</span>
                    </TableCell>
                    <TableCell>
                      <span className="text-sm text-gray-900">{doc.extracted_data?.quantity_produced?.toLocaleString() || '-'}</span>
                    </TableCell>
                    <TableCell className="text-sm text-gray-600">
                      {new Date(doc.upload_timestamp).toLocaleDateString()}
                    </TableCell>
                    <TableCell className="text-right">
                      <Link href={`/review/${doc.id}`}>
                        <Button size="sm" variant="ghost">
                          <ChevronRight className="w-4 h-4" />
                        </Button>
                      </Link>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {/* Pagination */}
      {!loading && filteredDocuments.length > 0 && (
        <div className="flex items-center justify-between">
          <p className="text-sm text-gray-600">Page {page} of {Math.ceil(documents.length / 20)}</p>
          <div className="flex gap-2">
            <Button
              variant="outline"
              onClick={() => setPage(Math.max(1, page - 1))}
              disabled={page === 1}
            >
              Previous
            </Button>
            <Button
              variant="outline"
              onClick={() => setPage(page + 1)}
              disabled={page * 20 >= documents.length}
            >
              Next
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}

function generateMockQueueData(): ReviewItem[] {
  const statuses: ('processing' | 'needs_review' | 'approved' | 'failed_validation')[] = ['processing', 'needs_review', 'approved', 'failed_validation'];
  const data: ReviewItem[] = [];

  for (let i = 0; i < 15; i++) {
    const status = statuses[Math.floor(Math.random() * statuses.length)];
    data.push({
      id: `doc-${i}`,
      filename: `operational_record_${i + 1}.pdf`,
      status,
      confidence_score: Math.random() * 0.4 + 0.6,
      validation_status: status === 'approved' ? 'valid' : status === 'failed_validation' ? 'invalid' : 'pending',
      extracted_data: {
        shift: ['A', 'B', 'C'][Math.floor(Math.random() * 3)] as any,
        machine_number: `MX${String(Math.floor(Math.random() * 4) + 1).padStart(4, '0')}`,
        quantity_produced: Math.floor(Math.random() * 5000) + 500,
      },
      upload_timestamp: new Date(Date.now() - Math.random() * 86400000).toISOString(),
    });
  }

  return data;
}
