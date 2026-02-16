/**
 * API types and interfaces
 */

export interface Transaction {
  id: number;
  transaction_id: string;
  account_id: string;
  customer_name: string;
  transaction_date: string;
  transaction_type: string;
  amount: number;
  recipient_account?: string;
  recipient_name?: string;
  description?: string;
  is_suspicious: boolean;
  suspicion_reason?: string;
  created_at: string;
  updated_at?: string;
}

export interface TransactionListResponse {
  total: number;
  page: number;
  page_size: number;
  transactions: Transaction[];
}

export interface SuspiciousActivityGroup {
  account_id: string;
  customer_name: string;
  pattern_type: string;
  transaction_ids: string[];
  total_amount: number;
  reason: string;
  transactions: Transaction[];
}

export interface SARNarrative {
  id: number;
  account_id: string;
  customer_name: string;
  summary: string;
  customer_behavior: string;
  suspicious_pattern: string;
  risk_explanation: string;
  transaction_timeline: string;
  full_narrative: string;
  status: string;
  created_at: string;
  updated_at?: string;
  version_count: number;
}

export interface SARVersion {
  id: number;
  narrative_id: number;
  version_number: number;
  editor_name: string;
  full_narrative: string;
  summary: string;
  customer_behavior: string;
  suspicious_pattern: string;
  risk_explanation: string;
  transaction_timeline: string;
  change_description?: string;
  created_at: string;
}

export interface SARGenerateRequest {
  transaction_ids: string[];
  editor_name: string;
}

export interface SARSaveRequest {
  narrative_id: number;
  editor_name: string;
  change_description?: string;
  summary?: string;
  customer_behavior?: string;
  suspicious_pattern?: string;
  risk_explanation?: string;
  transaction_timeline?: string;
  full_narrative?: string;
}

export interface DetectionStats {
  total_transactions: number;
  suspicious_transactions: number;
  suspicious_percentage: number;
}
