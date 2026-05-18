'use client';

import React from 'react';
import { AlertCircle, AlertTriangle, CheckCircle, Zap } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';

interface ConfidenceIndicatorProps {
  score: number;
  label?: string;
}

export function ConfidenceIndicator({ score, label }: ConfidenceIndicatorProps) {
  const percentage = Math.round(score * 100);
  let color = 'bg-green-500';
  let textColor = 'text-green-600';

  if (percentage < 60) {
    color = 'bg-red-500';
    textColor = 'text-red-600';
  } else if (percentage < 80) {
    color = 'bg-yellow-500';
    textColor = 'text-yellow-600';
  }

  return (
    <div className="flex items-center space-x-2">
      <div className="flex-1 bg-gray-200 rounded-full h-2">
        <div className={`h-2 rounded-full ${color}`} style={{ width: `${percentage}%` }} />
      </div>
      <span className={`text-sm font-semibold ${textColor}`}>{percentage}%</span>
      {label && <span className="text-xs text-gray-600">{label}</span>}
    </div>
  );
}

interface ValidationWarningProps {
  field: string;
  message: string;
  severity: 'warning' | 'error';
}

export function ValidationWarning({ field, message, severity }: ValidationWarningProps) {
  const isError = severity === 'error';

  return (
    <div className={`flex items-start space-x-2 rounded-md p-3 ${isError ? 'bg-red-50' : 'bg-yellow-50'}`}>
      {isError ? (
        <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
      ) : (
        <AlertTriangle className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5" />
      )}
      <div>
        <p className={`text-sm font-medium ${isError ? 'text-red-900' : 'text-yellow-900'}`}>{field}</p>
        <p className={`text-xs ${isError ? 'text-red-700' : 'text-yellow-700'}`}>{message}</p>
      </div>
    </div>
  );
}

interface AnomalyCardProps {
  type: string;
  message: string;
  severity: 'low' | 'medium' | 'high';
}

export function AnomalyCard({ type, message, severity }: AnomalyCardProps) {
  const severityStyles = {
    low: 'bg-blue-50 border-blue-200',
    medium: 'bg-yellow-50 border-yellow-200',
    high: 'bg-red-50 border-red-200',
  };

  const iconColor = {
    low: 'text-blue-600',
    medium: 'text-yellow-600',
    high: 'text-red-600',
  };

  return (
    <div className={`rounded-lg border p-3 ${severityStyles[severity]}`}>
      <div className="flex items-start space-x-2">
        <Zap className={`w-4 h-4 flex-shrink-0 mt-0.5 ${iconColor[severity]}`} />
        <div>
          <p className="text-sm font-semibold text-gray-900">{type}</p>
          <p className="text-xs text-gray-700 mt-1">{message}</p>
        </div>
      </div>
    </div>
  );
}

interface StatCardProps {
  label: string;
  value: string | number;
  icon?: React.ReactNode;
  trend?: number;
}

export function StatCard({ label, value, icon, trend }: StatCardProps) {
  return (
    <Card>
      <CardContent className="pt-6">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-xs font-medium text-gray-600 uppercase tracking-wide">{label}</p>
            <p className="text-2xl font-bold text-gray-900 mt-2">{value}</p>
            {trend && (
              <p className={`text-xs font-medium mt-2 ${trend > 0 ? 'text-green-600' : 'text-red-600'}`}>
                {trend > 0 ? '+' : ''}{trend}% from last period
              </p>
            )}
          </div>
          {icon && <div className="text-gray-400">{icon}</div>}
        </div>
      </CardContent>
    </Card>
  );
}

interface StatusBadgeProps {
  status: 'processing' | 'needs_review' | 'approved' | 'failed_validation';
}

export function StatusBadge({ status }: StatusBadgeProps) {
  const styles = {
    processing: 'bg-blue-100 text-blue-800',
    needs_review: 'bg-yellow-100 text-yellow-800',
    approved: 'bg-green-100 text-green-800',
    failed_validation: 'bg-red-100 text-red-800',
  };

  const labels = {
    processing: 'Processing',
    needs_review: 'Needs Review',
    approved: 'Approved',
    failed_validation: 'Failed',
  };

  return (
    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${styles[status]}`}>
      {labels[status]}
    </span>
  );
}
