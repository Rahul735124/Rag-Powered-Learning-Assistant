// Types mirroring the FastAPI backend responses.

export interface DocumentInfo {
  title: string | null;
  author: string | null;
  total_pages: number | null;
  word_count: number | null;
  character_count: number | null;
  headings: string[];
}

export interface UploadResponse {
  success: boolean;
  message: string;
  document_id: string;
  title: string;
  filename: string;
  file_type: string;
  total_chunks: number;
  vector_dimension: number;
  document_information: DocumentInfo;
}

export interface DocumentItem {
  document_id: string;
  student_id: string | null;
  title: string;
  author: string | null;
  subject: string | null;
  description: string | null;
  filename: string;
  file_type: string;
  total_pages: number | null;
  total_chunks: number;
  uploaded_at: string;
  word_count: number | null;
  character_count: number | null;
  headings: string[];
  file_path?: string;
}

export interface DocumentListResponse {
  success: boolean;
  total_documents: number;
  documents: DocumentItem[];
}

export interface DocumentDetailResponse {
  success: boolean;
  document: DocumentItem;
}

export interface DeleteResponse {
  success: boolean;
  message: string;
  document_id: string;
}

export interface Source {
  source: string;
  document_id: string;
  chunk_id: string;
  chunk_index: number;
  score: number;
}

export interface ChatResponse {
  answer: string;
  sources: Source[];
}
