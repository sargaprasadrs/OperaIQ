'use client';

import React, { useState, useEffect } from 'react';
import { useParams } from 'next/navigation';
import { AlertCircle, ChevronLeft, Save, Trash2, FileText } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { ValidationWarning, ConfidenceIndicator, AnomalyCard, StatusBadge } from '@/components/dashboard-components';
import { documentService } from '@/services/api';
import { validateExtractedFields, getAnomalyExplanation } from '@/lib/validation';
import Link from 'next/link';

interface DocumentReviewData {
  id: string;
  filename: string;
  status: 'processing' | 'needs_review' | 'approved' | 'failed_validation';
  confidence_score: number;
  extracted_data: any;
  confidence_scores: any;
  ocr_text: string;
  file_path: string;
}

export default function DocumentReviewPage() {
  const params = useParams();
  const documentId = params.id as string;

  const [document, setDocument] = useState<DocumentReviewData | null>(null);
  const [editedData, setEditedData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [validationErrors, setValidationErrors] = useState<any[]>([]);
  const [activeTab, setActiveTab] = useState<'extracted' | 'ocr' | 'history'>('extracted');

  useEffect(() => {
    fetchDocument();
  }, [documentId]);

  async function fetchDocument() {
    try {
      setLoading(true);
      setError(null);

      const result = await documentService.getDocument(documentId);
      setDocument(result);
      setEditedData(result.extracted_data);

      // Validate the extracted data
      const errors = validateExtractedFields(result.extracted_data);
      setValidationErrors(errors);
    } catch (err: any) {
      console.error('Failed to fetch document:', err);
      // Use mock data on error
      const mockDoc = generateMockDocument(documentId);
      setDocument(mockDoc);
      setEditedData(mockDoc.extracted_data);
      setValidationErrors(validateExtractedFields(mockDoc.extracted_data));
    } finally {
      setLoading(false);
    }
  }

  const handleFieldChange = (field: string, value: any) => {
    setEditedData((prev: any) => ({
      ...prev,
      [field]: value,
    }));

    // Revalidate
    const updatedData = { ...editedData, [field]: value };
    const errors = validateExtractedFields(updatedData);
    setValidationErrors(errors);
  };

  const handleApprove = async () => {
    try {
      setSaving(true);
      setError(null);

      await documentService.approveDocument(documentId, editedData);
      setDocument((prev) => prev ? { ...prev, status: 'approved' } : null);

      // Show success message
      alert('Document approved successfully');
    } catch (err: any) {
      setError(err.message || 'Failed to approve document');
    } finally {
      setSaving(false);
    }
  };

  const handleReject = async () => {
    try {
      setSaving(true);
      setError(null);

      await documentService.rejectDocument(documentId, 'User rejected during review');
      setDocument((prev) => prev ? { ...prev, status: 'failed_validation' } : null);

      alert('Document rejected');
    } catch (err: any) {
      setError(err.message || 'Failed to reject document');
    } finally {
      setSaving(false);
    }
  };

  const handleSaveChanges = async () => {
    try {
      setSaving(true);
      setError(null);

      await documentService.updateDocument(documentId, editedData);
      setDocument((prev) => prev ? { ...prev, extracted_data: editedData } : null);

      alert('Changes saved successfully');
    } catch (err: any) {
      setError(err.message || 'Failed to save changes');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="h-12 bg-gray-200 rounded animate-pulse w-48" />
        <div className="grid grid-cols-2 gap-6">
          <div className="h-96 bg-gray-200 rounded animate-pulse" />
          <div className="h-96 bg-gray-200 rounded animate-pulse" />
        </div>
      </div>
    );
  }

  if (!document) {
    return (
      <div className="text-center py-12">
        <AlertCircle className="w-12 h-12 text-red-600 mx-auto mb-4" />
        <h3 className="text-lg font-semibold text-gray-900">Document not found</h3>
        <Link href="/review">
          <Button className="mt-4">Back to Review Queue</Button>
        </Link>
      </div>
    );
  }

  const anomalies = generateAnomaliesForDocument(document);
  const criticalErrors = validationErrors.filter((e) => e.severity === 'error');

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <Link href="/review">
            <Button size="sm" variant="ghost">
              <ChevronLeft className="w-4 h-4 mr-2" />
              Back
            </Button>
          </Link>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{document.filename}</h1>
            <p className="text-gray-600 text-sm mt-1">
              Uploaded {new Date(document.upload_timestamp || Date.now()).toLocaleString()}
            </p>
          </div>
        </div>
        <StatusBadge status={document.status} />
      </div>

      {/* Error Alert */}
      {error && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Error</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Critical Errors */}
      {criticalErrors.length > 0 && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Validation Issues</AlertTitle>
          <AlertDescription className="space-y-1 mt-2">
            {criticalErrors.map((err, i) => (
              <div key={i}>{err.message}</div>
            ))}
          </AlertDescription>
        </Alert>
      )}

      {/* Main Content Grid */}
      <div className="grid grid-cols-2 gap-6">
        {/* Left: Document Preview */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <FileText className="w-5 h-5" />
              <span>Document Preview</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="bg-gray-100 rounded-lg h-96 flex items-center justify-center border-2 border-dashed border-gray-300">
              <div className="text-center">
                <FileText className="w-12 h-12 text-gray-400 mx-auto mb-2" />
                <p className="text-sm text-gray-600">Document preview unavailable</p>
                <p className="text-xs text-gray-500 mt-1">{document.filename}</p>
              </div>
            </div>
            {document.ocr_text && (
              <div className="mt-4 p-3 bg-gray-50 rounded text-xs text-gray-700 max-h-24 overflow-y-auto font-mono">
                {document.ocr_text.substring(0, 200)}...
              </div>
            )}
          </CardContent>
        </Card>

        {/* Right: Extracted Data & Edit */}
        <div className="space-y-6">
          {/* Confidence & Status */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Overall Confidence Score</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <ConfidenceIndicator score={document.confidence_score} label="AI Extraction Confidence" />
              </div>
              <div className="text-sm text-gray-600">
                <p className="font-medium text-gray-900">Processing Status</p>
                <p className="mt-1">
                  {document.status === 'processing' && '🔄 Currently processing...'}
                  {document.status === 'needs_review' && '👁️ Awaiting manual review'}
                  {document.status === 'approved' && '✅ Approved and stored'}
                  {document.status === 'failed_validation' && '❌ Failed validation'}
                </p>
              </div>
            </CardContent>
          </Card>

          {/* Anomalies */}
          {anomalies.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">AI Insights</CardTitle>
                <CardDescription>Detected anomalies and patterns</CardDescription>
              </CardHeader>
              <CardContent className="space-y-2">
                {anomalies.map((anomaly, i) => (
                  <AnomalyCard
                    key={i}
                    type={anomaly.type}
                    message={anomaly.message}
                    severity={anomaly.severity}
                  />
                ))}
              </CardContent>
            </Card>
          )}
        </div>
      </div>

      {/* Extracted Fields Editing */}
      <Card>
        <CardHeader>
          <CardTitle>Extracted Operational Data</CardTitle>
          <CardDescription>Review and correct extracted fields</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 gap-6">
            {/* Sl.No */}
            <div>
              <label className="block text-sm font-medium text-gray-900 mb-1.5">Sl.No</label>
              <Input
                type="number"
                value={editedData?.serial_number ?? ''}
                onChange={(e) => handleFieldChange('serial_number', parseInt(e.target.value) || 0)}
              />
              {document.confidence_scores?.serial_number && (
                <p className="text-xs text-gray-600 mt-1">
                  Confidence: {Math.round(document.confidence_scores.serial_number * 100)}%
                </p>
              )}
            </div>

            {/* Date */}
            <div>
              <label className="block text-sm font-medium text-gray-900 mb-1.5">Date</label>
              <Input
                type="text"
                placeholder="DD/MM/YY"
                value={editedData?.date || ''}
                onChange={(e) => handleFieldChange('date', e.target.value)}
              />
              {document.confidence_scores?.date && (
                <p className="text-xs text-gray-600 mt-1">
                  Confidence: {Math.round(document.confidence_scores.date * 100)}%
                </p>
              )}
            </div>

            {/* Shift */}
            <div>
              <label className="block text-sm font-medium text-gray-900 mb-1.5">Shift</label>
              <select
                value={editedData?.shift || ''}
                onChange={(e) => handleFieldChange('shift', e.target.value)}
                className="w-full h-10 px-3 rounded-md border border-gray-300 focus:border-blue-500 focus:ring-2 focus:ring-blue-500"
              >
                <option value="">Select shift</option>
                <option value="I">I</option>
                <option value="II">II</option>
                <option value="III">III</option>
                <option value="A">A</option>
                <option value="B">B</option>
                <option value="C">C</option>
              </select>
              {document.confidence_scores?.shift && (
                <p className="text-xs text-gray-600 mt-1">
                  Confidence: {Math.round(document.confidence_scores.shift * 100)}%
                </p>
              )}
            </div>

            {/* Employee Number */}
            <div>
              <label className="block text-sm font-medium text-gray-900 mb-1.5">Emp. No</label>
              <Input
                value={editedData?.employee_number || ''}
                onChange={(e) => handleFieldChange('employee_number', e.target.value)}
              />
            </div>

            {/* Operation Code */}
            <div>
              <label className="block text-sm font-medium text-gray-900 mb-1.5">Opn Code</label>
              <Input
                value={editedData?.operation_code || ''}
                onChange={(e) => handleFieldChange('operation_code', e.target.value)}
              />
            </div>

            {/* Machine Number */}
            <div>
              <label className="block text-sm font-medium text-gray-900 mb-1.5">Machine Number</label>
              <Input
                value={editedData?.machine_number || ''}
                onChange={(e) => handleFieldChange('machine_number', e.target.value)}
                placeholder="Format: XX0000 (e.g., MX0001)"
              />
              {document.confidence_scores?.machine_number && (
                <p className="text-xs text-gray-600 mt-1">
                  Confidence: {Math.round(document.confidence_scores.machine_number * 100)}%
                </p>
              )}
            </div>

            {/* Work Order Number */}
            <div>
              <label className="block text-sm font-medium text-gray-900 mb-1.5">Work Order No.</label>
              <Input
                value={editedData?.work_order_number || ''}
                onChange={(e) => handleFieldChange('work_order_number', e.target.value)}
              />
            </div>

            {/* Quantity Produced */}
            <div>
              <label className="block text-sm font-medium text-gray-900 mb-1.5">Quantity Produced</label>
              <Input
                type="number"
                value={editedData?.quantity_produced || ''}
                onChange={(e) => handleFieldChange('quantity_produced', parseInt(e.target.value) || 0)}
              />
              {document.confidence_scores?.quantity_produced && (
                <p className="text-xs text-gray-600 mt-1">
                  Confidence: {Math.round(document.confidence_scores.quantity_produced * 100)}%
                </p>
              )}
            </div>

            {/* Time Taken */}
            <div>
              <label className="block text-sm font-medium text-gray-900 mb-1.5">Time Taken (in hrs)</label>
              <Input
                type="number"
                step="0.1"
                value={editedData?.time_taken || ''}
                onChange={(e) => handleFieldChange('time_taken', parseFloat(e.target.value) || 0)}
              />
            </div>
          </div>

          {/* Validation Warnings */}
          {validationErrors.length > 0 && (
            <div className="mt-6 space-y-2">
              <h3 className="font-medium text-gray-900 text-sm">Validation Warnings</h3>
              <div className="space-y-2">
                {validationErrors.map((err, i) => (
                  <ValidationWarning key={i} field={err.field} message={err.message} severity={err.severity} />
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Actions */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <Button
            variant="outline"
            onClick={handleReject}
            disabled={saving}
          >
            <Trash2 className="w-4 h-4 mr-2" />
            Reject Document
          </Button>
        </div>
        <div className="flex items-center space-x-3">
          <Button
            variant="outline"
            onClick={handleSaveChanges}
            disabled={saving}
          >
            <Save className="w-4 h-4 mr-2" />
            Save Changes
          </Button>
          <Button
            onClick={handleApprove}
            disabled={saving || criticalErrors.length > 0}
          >
            {saving ? 'Processing...' : 'Approve & Save'}
          </Button>
        </div>
      </div>
    </div>
  );
}

function generateMockDocument(id: string) {
  return {
    id,
    filename: `operational_record_${id}.pdf`,
    status: 'needs_review' as const,
    confidence_score: 0.87,
    upload_timestamp: new Date(Date.now() - 3600000).toISOString(),
    extracted_data: {
      serial_number: 1,
      date: '20/04/26',
      shift: 'I',
      employee_number: 'BT4710',
      operation_code: '856430',
      machine_number: 'MC-730',
      work_order_number: '165460',
      quantity_produced: 25,
      time_taken: 4.0,
    },
    confidence_scores: {
      serial_number: 0.90,
      date: 0.95,
      shift: 0.92,
      employee_number: 0.88,
      operation_code: 0.85,
      machine_number: 0.91,
      work_order_number: 0.89,
      quantity_produced: 0.87,
      time_taken: 0.80,
      overall: 0.87,
    },
    ocr_text: 'S.No 1 Date 20/4/26 Shift I Emp BT4710 Opn 856430 Machine MC-730 WO 165460 Qty 25 Time 4.0',
    file_path: '/uploads/doc_2024_01_15.pdf',
  };
}

function generateAnomaliesForDocument(doc: DocumentReviewData) {
  const anomalies = [];

  if (doc.extracted_data.quantity_produced > 8000) {
    anomalies.push({
      type: 'High Quantity Alert',
      message: 'Quantity produced exceeds typical shift output. Review for accuracy.',
      severity: 'high' as const,
    });
  }

  if (doc.extracted_data.time_taken < 60) {
    anomalies.push({
      type: 'Unusually Fast',
      message: 'Operation completed faster than typical baseline.',
      severity: 'medium' as const,
    });
  }

  if (doc.confidence_score < 0.75) {
    anomalies.push({
      type: 'Low Confidence',
      message: 'Extraction confidence below recommended threshold (75%).',
      severity: 'medium' as const,
    });
  }

  return anomalies;
}
