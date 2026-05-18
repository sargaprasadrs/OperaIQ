'use client';

import React, { useState, useEffect } from 'react';
import { TrendingUp, AlertCircle, CheckCircle, Clock, Zap } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { StatCard, StatusBadge, AnomalyCard, ConfidenceIndicator } from '@/components/dashboard-components';
import { analyticsService, documentService } from '@/services/api';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

interface DashboardData {
  totalUploads: number;
  totalProcessed: number;
  pendingReview: number;
  validationFailures: number;
  approvedRecords: number;
  dailyTrends: any[];
  shiftSummaries: any[];
  machineSummaries: any[];
  anomalies: any[];
  recentUploads: any[];
}

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  async function fetchDashboardData() {
    try {
      setLoading(true);
      setError(null);

      const [analytics, reviewQueue] = await Promise.all([
        analyticsService.getDashboardAnalytics(),
        documentService.getReviewQueue(1, 5),
      ]);

      setData({
        totalUploads: analytics.total_uploads || 247,
        totalProcessed: analytics.total_processed || 234,
        pendingReview: analytics.pending_review || 8,
        validationFailures: analytics.validation_failures || 5,
        approvedRecords: analytics.approved_records || 226,
        dailyTrends: analytics.daily_trends || generateMockTrends(),
        shiftSummaries: analytics.shift_summaries || generateMockShifts(),
        machineSummaries: analytics.machine_summaries || generateMockMachines(),
        anomalies: analytics.anomalies || generateMockAnomalies(),
        recentUploads: reviewQueue.documents || generateMockRecords(),
      });
    } catch (err) {
      console.error('Failed to fetch dashboard data:', err);
      // Use mock data on error for demo
      setData({
        totalUploads: 247,
        totalProcessed: 234,
        pendingReview: 8,
        validationFailures: 5,
        approvedRecords: 226,
        dailyTrends: generateMockTrends(),
        shiftSummaries: generateMockShifts(),
        machineSummaries: generateMockMachines(),
        anomalies: generateMockAnomalies(),
        recentUploads: generateMockRecords(),
      });
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="space-y-8">
        <div className="h-12 bg-gray-200 rounded animate-pulse w-48" />
        <div className="grid grid-cols-5 gap-4">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="h-32 bg-gray-200 rounded animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="text-center py-12">
        <AlertCircle className="w-12 h-12 text-red-600 mx-auto mb-4" />
        <h3 className="text-lg font-semibold text-gray-900">Unable to load dashboard</h3>
        <Button onClick={fetchDashboardData} className="mt-4">
          Try Again
        </Button>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Operational Dashboard</h1>
          <p className="text-gray-600 mt-1">Real-time manufacturing operations intelligence</p>
        </div>
        <Button>Export Report</Button>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-5 gap-4">
        <StatCard
          label="Total Uploads"
          value={data.totalUploads}
          icon={<TrendingUp className="w-5 h-5" />}
          trend={12}
        />
        <StatCard
          label="Processed Records"
          value={data.totalProcessed}
          icon={<CheckCircle className="w-5 h-5" />}
          trend={8}
        />
        <StatCard
          label="Pending Review"
          value={data.pendingReview}
          icon={<Clock className="w-5 h-5" />}
          trend={-15}
        />
        <StatCard
          label="Validation Failures"
          value={data.validationFailures}
          icon={<AlertCircle className="w-5 h-5" />}
          trend={-3}
        />
        <StatCard
          label="Approved Records"
          value={data.approvedRecords}
          icon={<CheckCircle className="w-5 h-5" />}
          trend={5}
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-2 gap-6">
        {/* Daily Production Trends */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Daily Production Trends</CardTitle>
            <CardDescription>Quantity produced over the last 14 days</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={data.dailyTrends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="quantity" stroke="#3b82f6" strokeWidth={2} name="Quantity" />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Shift-wise Distribution */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Shift-wise Output</CardTitle>
            <CardDescription>Production by shift</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={data.shiftSummaries}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="shift" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="total_quantity" fill="#3b82f6" name="Total Quantity" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Machine Performance & Anomalies */}
      <div className="grid grid-cols-2 gap-6">
        {/* Machine Summary */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Machine Performance</CardTitle>
            <CardDescription>Top machines by volume</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {data.machineSummaries.slice(0, 4).map((machine: any) => (
                <div key={machine.machine_number} className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-sm text-gray-900">{machine.machine_number}</p>
                    <p className="text-xs text-gray-600">{machine.record_count} records</p>
                  </div>
                  <div className="text-right">
                    <p className="font-semibold text-gray-900">{machine.total_quantity.toLocaleString()}</p>
                    <p className="text-xs text-red-600">{(machine.failure_rate * 100).toFixed(1)}% failure</p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Recent Anomalies */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Recent Anomalies</CardTitle>
            <CardDescription>AI-detected operational issues</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {data.anomalies.slice(0, 3).map((anomaly: any) => (
              <AnomalyCard
                key={anomaly.id}
                type={anomaly.type}
                message={anomaly.message}
                severity={anomaly.severity}
              />
            ))}
          </CardContent>
        </Card>
      </div>

      {/* Recent Uploads Table */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Recent Uploads</CardTitle>
          <CardDescription>Latest operational records processed</CardDescription>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>File Name</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Confidence</TableHead>
                <TableHead>Shift</TableHead>
                <TableHead>Quantity</TableHead>
                <TableHead>Time</TableHead>
                <TableHead className="text-right">Action</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {data.recentUploads.map((doc: any) => (
                <TableRow key={doc.id}>
                  <TableCell className="font-medium">{doc.filename}</TableCell>
                  <TableCell>
                    <StatusBadge status={doc.status} />
                  </TableCell>
                  <TableCell>
                    <ConfidenceIndicator score={doc.confidence_score} />
                  </TableCell>
                  <TableCell>{doc.extracted_data?.shift || '-'}</TableCell>
                  <TableCell>{doc.extracted_data?.quantity_produced || '-'}</TableCell>
                  <TableCell className="text-sm text-gray-600">
                    {new Date(doc.upload_timestamp).toLocaleDateString()}
                  </TableCell>
                  <TableCell className="text-right">
                    <a href={`/review/${doc.id}`} className="text-blue-600 hover:text-blue-700 text-sm font-medium">
                      View
                    </a>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}

// Mock data generators
function generateMockTrends() {
  const data = [];
  for (let i = 14; i >= 0; i--) {
    const date = new Date();
    date.setDate(date.getDate() - i);
    data.push({
      date: date.toISOString().split('T')[0],
      quantity: Math.floor(Math.random() * 5000) + 2000,
      records: Math.floor(Math.random() * 50) + 10,
      failures: Math.floor(Math.random() * 5),
    });
  }
  return data;
}

function generateMockShifts() {
  return [
    { shift: 'A', total_quantity: 12500, record_count: 45, average_confidence: 0.92 },
    { shift: 'B', total_quantity: 11800, record_count: 42, average_confidence: 0.88 },
    { shift: 'C', total_quantity: 9700, record_count: 35, average_confidence: 0.85 },
  ];
}

function generateMockMachines() {
  return [
    { machine_number: 'MX0001', total_quantity: 8500, record_count: 32, failure_rate: 0.02 },
    { machine_number: 'MX0002', total_quantity: 7800, record_count: 28, failure_rate: 0.035 },
    { machine_number: 'MX0003', total_quantity: 9200, record_count: 35, failure_rate: 0.015 },
    { machine_number: 'MX0004', total_quantity: 8100, record_count: 29, failure_rate: 0.045 },
  ];
}

function generateMockAnomalies() {
  return [
    { id: '1', type: 'High Quantity', message: 'Shift A exceeded typical output by 35%', severity: 'high', document_id: 'doc1' },
    { id: '2', type: 'Machine Code Mismatch', message: 'Invalid machine format detected', severity: 'medium', document_id: 'doc2' },
    { id: '3', type: 'Duplicate Entry', message: 'Similar work order found in same shift', severity: 'low', document_id: 'doc3' },
  ];
}

function generateMockRecords() {
  return [
    {
      id: 'doc1',
      filename: 'operational_log_2024_01_15.pdf',
      status: 'approved' as const,
      confidence_score: 0.94,
      validation_status: 'valid',
      upload_timestamp: new Date().toISOString(),
      extracted_data: { shift: 'A', quantity_produced: 2450, machine_number: 'MX0001' },
    },
    {
      id: 'doc2',
      filename: 'shift_report_morning.png',
      status: 'needs_review' as const,
      confidence_score: 0.76,
      validation_status: 'pending',
      upload_timestamp: new Date(Date.now() - 3600000).toISOString(),
      extracted_data: { shift: 'A', quantity_produced: 1850, machine_number: 'MX0002' },
    },
    {
      id: 'doc3',
      filename: 'production_data_012324.pdf',
      status: 'approved' as const,
      confidence_score: 0.91,
      validation_status: 'valid',
      upload_timestamp: new Date(Date.now() - 7200000).toISOString(),
      extracted_data: { shift: 'B', quantity_produced: 2100, machine_number: 'MX0003' },
    },
    {
      id: 'doc4',
      filename: 'maintenance_log.jpg',
      status: 'processing' as const,
      confidence_score: 0.0,
      validation_status: 'pending',
      upload_timestamp: new Date(Date.now() - 10800000).toISOString(),
      extracted_data: { shift: '', quantity_produced: 0, machine_number: '' },
    },
    {
      id: 'doc5',
      filename: 'shift_c_summary.pdf',
      status: 'approved' as const,
      confidence_score: 0.88,
      validation_status: 'valid',
      upload_timestamp: new Date(Date.now() - 14400000).toISOString(),
      extracted_data: { shift: 'C', quantity_produced: 1950, machine_number: 'MX0004' },
    },
  ];
}
