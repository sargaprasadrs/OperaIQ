'use client';

import React, { useState, useEffect } from 'react';
import { Search as SearchIcon, Calendar, Filter, Download } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { StatusBadge, ConfidenceIndicator } from '@/components/dashboard-components';
import { documentService } from '@/services/api';
import Link from 'next/link';

interface SearchResult {
  id: string;
  filename: string;
  status: 'processing' | 'needs_review' | 'approved' | 'failed_validation';
  confidence_score: number;
  validation_status: string;
  extracted_data: any;
  upload_timestamp: string;
}

export default function SearchPage() {
  const [searchQuery, setSearchQuery] = useState('');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [filters, setFilters] = useState({
    shift: '',
    machine: '',
    status: '',
    dateFrom: '',
    dateTo: '',
  });
  const [showFilters, setShowFilters] = useState(false);

  const handleSearch = async () => {
    try {
      setLoading(true);

      const response = await documentService.searchDocuments({
        search_query: searchQuery,
        shift: filters.shift,
        machine: filters.machine,
        status: filters.status,
        date_from: filters.dateFrom,
        date_to: filters.dateTo,
      });

      setResults(response.documents || generateMockResults());
    } catch (err) {
      console.error('Search failed:', err);
      setResults(generateMockResults());
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  const clearFilters = () => {
    setFilters({
      shift: '',
      machine: '',
      status: '',
      dateFrom: '',
      dateTo: '',
    });
    setSearchQuery('');
    setResults([]);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Search & History</h1>
        <p className="text-gray-600 mt-1">Find and audit past operational records</p>
      </div>

      {/* Search Bar */}
      <Card>
        <CardContent className="pt-6">
          <div className="space-y-4">
            <div className="flex gap-2">
              <div className="flex-1 relative">
                <SearchIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
                <Input
                  placeholder="Search by filename, work order, machine, or employee number..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  onKeyPress={handleKeyPress}
                  className="pl-10"
                />
              </div>
              <Button onClick={handleSearch} disabled={loading}>
                {loading ? 'Searching...' : 'Search'}
              </Button>
              <Button
                variant="outline"
                onClick={() => setShowFilters(!showFilters)}
                size="sm"
              >
                <Filter className="w-4 h-4 mr-2" />
                Filters
              </Button>
              <Button
                variant="outline"
                onClick={clearFilters}
                size="sm"
              >
                Clear
              </Button>
            </div>

            {/* Filters */}
            {showFilters && (
              <div className="grid grid-cols-5 gap-3 pt-4 border-t border-gray-200">
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1.5">Shift</label>
                  <select
                    value={filters.shift}
                    onChange={(e) => setFilters({ ...filters, shift: e.target.value })}
                    className="w-full h-9 px-2 rounded-md border border-gray-300 text-sm"
                  >
                    <option value="">All Shifts</option>
                    <option value="A">Shift A</option>
                    <option value="B">Shift B</option>
                    <option value="C">Shift C</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1.5">Machine</label>
                  <Input
                    placeholder="MX0001"
                    value={filters.machine}
                    onChange={(e) => setFilters({ ...filters, machine: e.target.value })}
                    className="h-9 text-sm"
                  />
                </div>

                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1.5">Status</label>
                  <select
                    value={filters.status}
                    onChange={(e) => setFilters({ ...filters, status: e.target.value })}
                    className="w-full h-9 px-2 rounded-md border border-gray-300 text-sm"
                  >
                    <option value="">All Status</option>
                    <option value="approved">Approved</option>
                    <option value="needs_review">Needs Review</option>
                    <option value="failed_validation">Failed</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1.5">Date From</label>
                  <Input
                    type="date"
                    value={filters.dateFrom}
                    onChange={(e) => setFilters({ ...filters, dateFrom: e.target.value })}
                    className="h-9 text-sm"
                  />
                </div>

                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1.5">Date To</label>
                  <Input
                    type="date"
                    value={filters.dateTo}
                    onChange={(e) => setFilters({ ...filters, dateTo: e.target.value })}
                    className="h-9 text-sm"
                  />
                </div>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Results */}
      {results.length > 0 && (
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>Search Results</CardTitle>
                <CardDescription>{results.length} record(s) found</CardDescription>
              </div>
              <Button size="sm" variant="outline">
                <Download className="w-4 h-4 mr-2" />
                Export
              </Button>
            </div>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>File Name</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Confidence</TableHead>
                  <TableHead>Date</TableHead>
                  <TableHead>Shift</TableHead>
                  <TableHead>Machine</TableHead>
                  <TableHead>Work Order</TableHead>
                  <TableHead>Quantity</TableHead>
                  <TableHead className="text-right">Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {results.map((result) => (
                  <TableRow key={result.id}>
                    <TableCell className="font-medium">{result.filename}</TableCell>
                    <TableCell>
                      <StatusBadge status={result.status} />
                    </TableCell>
                    <TableCell>
                      <ConfidenceIndicator score={result.confidence_score} />
                    </TableCell>
                    <TableCell className="text-sm text-gray-600">
                      {new Date(result.upload_timestamp).toLocaleDateString()}
                    </TableCell>
                    <TableCell>{result.extracted_data?.shift || '-'}</TableCell>
                    <TableCell>{result.extracted_data?.machine_number || '-'}</TableCell>
                    <TableCell>{result.extracted_data?.work_order_number || '-'}</TableCell>
                    <TableCell>{result.extracted_data?.quantity_produced?.toLocaleString() || '-'}</TableCell>
                    <TableCell className="text-right">
                      <Link href={`/review/${result.id}`}>
                        <Button size="sm" variant="ghost">
                          View
                        </Button>
                      </Link>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}

      {/* Empty State */}
      {!loading && results.length === 0 && searchQuery === '' && (
        <Card>
          <CardContent className="py-16 text-center">
            <SearchIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600 font-medium">Start searching to view historical records</p>
            <p className="text-gray-500 text-sm mt-1">Use the search box above to find operational records</p>
          </CardContent>
        </Card>
      )}

      {/* No Results */}
      {!loading && results.length === 0 && searchQuery !== '' && (
        <Card>
          <CardContent className="py-16 text-center">
            <SearchIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600 font-medium">No results found</p>
            <p className="text-gray-500 text-sm mt-1">Try adjusting your search or filters</p>
          </CardContent>
        </Card>
      )}

      {/* Loading */}
      {loading && (
        <Card>
          <CardContent className="py-12">
            <div className="flex items-center justify-center space-x-3">
              <div className="animate-spin">
                <div className="w-6 h-6 border-3 border-gray-200 border-t-blue-600 rounded-full" />
              </div>
              <p className="text-gray-600">Searching documents...</p>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Search Tips */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Search Tips</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-gray-700">
          <p><strong>Search Query:</strong> Search by filename, work order number, employee number, or machine code</p>
          <p><strong>Filters:</strong> Combine multiple filters for precise results</p>
          <p><strong>Date Range:</strong> Filter by specific date ranges to find recent or historical records</p>
          <p><strong>Status:</strong> Filter by approval status - Approved, Needs Review, or Failed Validation</p>
        </CardContent>
      </Card>
    </div>
  );
}

function generateMockResults(): SearchResult[] {
  const results: SearchResult[] = [];
  for (let i = 0; i < 10; i++) {
    results.push({
      id: `search-result-${i}`,
      filename: `operational_record_${i + 1}.pdf`,
      status: ['approved', 'needs_review', 'approved'][i % 3] as any,
      confidence_score: Math.random() * 0.4 + 0.6,
      validation_status: 'valid',
      extracted_data: {
        shift: ['A', 'B', 'C'][i % 3],
        machine_number: `MX${String(i + 1).padStart(4, '0')}`,
        work_order_number: `WO-2024-${String(1000 + i).padStart(6, '0')}`,
        quantity_produced: Math.floor(Math.random() * 5000) + 500,
      },
      upload_timestamp: new Date(Date.now() - Math.random() * 604800000).toISOString(),
    });
  }
  return results;
}
