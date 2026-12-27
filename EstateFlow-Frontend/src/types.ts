export type EnquiryType = "rental" | "sales";
export type EnquiryStatus =
  | "NEW"
  | "UNDER_REVIEW"
  | "AWAITING_INFORMATION"
  | "CONTACTED"
  | "VIEWING_ARRANGED"
  | "CLOSED";
export type AIStatus = "PENDING" | "PROCESSING" | "AWAITING_REVIEW" | "FAILED";
export type CustomerMatchStatus = "NOT_CHECKED" | "NEW_CUSTOMER" | "MATCHED" | "REVIEW_REQUIRED";
export type ReviewStatus = "PENDING" | "APPROVED" | "REJECTED";
export type ClassificationStatus = "MATCH" | "CONFLICT" | "UNCERTAIN";

export interface EnquiryListItem {
  enquiry_id: number;
  customer_id: number | null;
  property_reference: string | null;
  enquiry_type: EnquiryType;
  message: string;
  enquiry_status: EnquiryStatus;
  ai_processing_status: AIStatus;
  customer_match_status: CustomerMatchStatus;
  submitted_customer_name: string;
  submitted_email: string | null;
  submitted_phone: string | null;
  created_at: string;
  customer_full_name: string | null;
  extraction_id: number | null;
  extraction_status: string | null;
  review_status: ReviewStatus | null;
  classification_status: ClassificationStatus | null;
}

export interface EnquiryListResponse {
  total_returned: number;
  limit: number;
  offset: number;
  enquiries: EnquiryListItem[];
}

export interface Extraction {
  extraction_id: number;
  enquiry_id: number;
  attempt_number: number;
  extraction_status: string;
  detected_enquiry_type: EnquiryType | "unknown" | null;
  classification_status: ClassificationStatus | null;
  budget_amount: number | null;
  budget_frequency: "MONTHLY" | "WEEKLY" | "TOTAL" | "UNKNOWN" | null;
  budget_is_approximate: boolean | null;
  viewing_preference: string | null;
  preferred_contact_method: "EMAIL" | "PHONE" | "UNKNOWN" | null;
  customer_requirements: string[] | null;
  missing_information: string[] | null;
  requires_human_review: boolean;
  error_message: string | null;
  review_status: ReviewStatus;
  reviewed_by: string | null;
  reviewed_at: string | null;
  review_notes: string | null;
  created_at?: string;
  review_id?: number | null;
  corrected_enquiry_type?: EnquiryType | null;
  corrected_budget_amount?: number | null;
  corrected_budget_frequency?: string | null;
  corrected_budget_is_approximate?: boolean | null;
  corrected_viewing_preference?: string | null;
  corrected_contact_method?: string | null;
  corrected_customer_requirements?: string[] | null;
  correction_reason?: string | null;
  correction_reviewed_by?: string | null;
  correction_created_at?: string | null;
}

export interface EnquiryDetail {
  enquiry_id: number;
  customer_id: number | null;
  property_reference: string | null;
  enquiry_type: EnquiryType;
  message: string;
  enquiry_status: EnquiryStatus;
  ai_processing_status: AIStatus;
  customer_match_status: CustomerMatchStatus;
  submitted_customer_name: string;
  submitted_email: string | null;
  submitted_phone: string | null;
  created_at: string;
  customer_full_name: string | null;
  customer_email: string | null;
  customer_phone: string | null;
}

export interface EnquiryDetailResponse {
  enquiry: EnquiryDetail;
  ai_extraction: Extraction | null;
  approved_information: Record<string, unknown> | null;
}

export interface ExtractionResponse {
  extraction: Extraction;
}

export interface SubmitEnquiryPayload {
  customer_name: string;
  email?: string | null;
  phone?: string | null;
  property_reference?: string | null;
  enquiry_type: EnquiryType;
  message: string;
}

export interface SubmitEnquiryResponse {
  message: string;
  customer_id: number | null;
  enquiry_id: number;
  extraction_id: number;
  attempt_number: number;
  enquiry_status: EnquiryStatus;
  ai_processing_status: AIStatus;
  customer_match_status: CustomerMatchStatus;
  classification_status?: ClassificationStatus;
  requires_human_review?: boolean;
  extraction?: Record<string, unknown>;
}

export interface CorrectionPayload {
  corrected_enquiry_type?: EnquiryType | null;
  corrected_budget_amount?: number | null;
  corrected_budget_frequency?: "MONTHLY" | "WEEKLY" | "TOTAL" | "UNKNOWN" | null;
  corrected_budget_is_approximate?: boolean | null;
  corrected_viewing_preference?: string | null;
  corrected_contact_method?: "EMAIL" | "PHONE" | "UNKNOWN" | null;
  corrected_customer_requirements?: string[] | null;
  correction_reason: string;
  reviewed_by: string;
}

export interface ReviewPayload {
  decision: "APPROVED" | "REJECTED";
  reviewed_by: string;
  review_notes?: string | null;
}
