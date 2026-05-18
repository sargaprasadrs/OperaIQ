export type Document = {
  id: string;
  filename: string;
  upload_timestamp: string;
  status: 'processing' | 'needs_review' | 'approved' | 'failed_validation';
  confidence_score: number;
  validation_status: 'valid' | 'invalid' | 'pending';
  extracted_data: ExtractedFields;
  ocr_text: string;
  file_path: string;
};

export type ExtractedFields = {
  serial_number?: number;
  date: string;
  shift: 'I' | 'II' | 'III' | 'A' | 'B' | 'C' | '';
  employee_number: string;
  operation_code: string;
  machine_number: string;
  work_order_number: string;
  quantity_produced: number;
  time_taken: number;
};

export type ConfidenceScores = {
  serial_number?: number;
  date: number;
  shift: number;
  employee_number: number;
  operation_code: number;
  machine_number: number;
  work_order_number: number;
  quantity_produced: number;
  time_taken: number;
  overall: number;
};

export type ValidationError = {
  field: string;
  message: string;
  severity: 'warning' | 'error';
};

export type AnalyticsData = {
  total_uploads: number;
  total_processed: number;
  pending_review: number;
  validation_failures: number;
  approved_records: number;
  daily_trends: DailyTrend[];
  shift_summaries: ShiftSummary[];
  machine_summaries: MachineSummary[];
  anomalies: Anomaly[];
};

export type DailyTrend = {
  date: string;
  quantity: number;
  records: number;
  failures: number;
};

export type ShiftSummary = {
  shift: string;
  total_quantity: number;
  record_count: number;
  average_confidence: number;
};

export type MachineSummary = {
  machine_number: string;
  total_quantity: number;
  record_count: number;
  failure_rate: number;
};

export type Anomaly = {
  id: string;
  type: string;
  message: string;
  document_id: string;
  severity: 'low' | 'medium' | 'high';
};

export type SearchFilters = {
  shift?: string;
  machine?: string;
  status?: string;
  date_from?: string;
  date_to?: string;
  search_query?: string;
};
