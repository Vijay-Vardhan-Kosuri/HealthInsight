export type RoleCode =
  | "super_admin"
  | "hospital_admin"
  | "doctor"
  | "data_analyst"
  | "patient";

export interface UserProfile {
  id: string;
  email: string;
  username: string;
  first_name: string;
  last_name: string;
  full_name: string;
  phone: string;
  job_title: string;
  license_number: string;
  organization: string | null;
  organization_name: string;
  department: string | null;
  department_name: string;
  is_active: boolean;
  is_verified: boolean;
  mfa_enabled: boolean;
  roles: RoleCode[];
  permissions: string[];
  last_login: string | null;
  created_at: string;
}

export interface PaginatedResponse<T> {
  count: number;
  total_pages: number;
  current_page: number;
  page_size: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface Patient {
  id: string;
  patient_code: string;
  user: string | null;
  organization: string;
  organization_name: string;
  department: string | null;
  department_name: string;
  assigned_doctor: string | null;
  assigned_doctor_name: string;
  first_name: string;
  last_name: string;
  full_name: string;
  date_of_birth: string;
  age: number;
  sex: "MALE" | "FEMALE" | "OTHER";
  blood_group: string;
  height_cm: number | null;
  weight_kg: number | null;
  bmi: number | null;
  systolic_bp: number | null;
  diastolic_bp: number | null;
  blood_pressure: string;
  heart_rate: number | null;
  smoking_status: string;
  alcohol_use: string;
  status: string;
  notes: string;
  is_archived: boolean;
  created_at: string;
  contact?: {
    email: string;
    phone: string;
    emergency_contact_name: string;
    emergency_contact_phone: string;
    address: string;
    city: string;
    state: string;
    postal_code: string;
    country: string;
  };
}

export interface PredictionRecord {
  id: string;
  patient: string | null;
  patient_name: string;
  patient_code: string;
  model_version: string;
  model_version_tag: string;
  algorithm: string;
  disease_type: "DIABETES" | "CARDIOVASCULAR" | "HYPERTENSION" | "CKD";
  input_features: Record<string, string | number>;
  risk_category: "LOW" | "MODERATE" | "HIGH" | "CRITICAL";
  probability: number;
  contributing_features: Array<{ feature: string; importance: number }>;
  disclaimer: string;
  clinician_reviewed: boolean;
  reviewed_by_name: string;
  review_notes: string;
  approved_for_patient: boolean;
  predicted_at: string;
}

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  category: string;
  status: "UNREAD" | "READ" | "ARCHIVED";
  read_at: string | null;
  created_at: string;
}
