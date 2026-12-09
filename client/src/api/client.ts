import type {
  ChatResponse,
  DeleteResponse,
  DocumentDetailResponse,
  DocumentListResponse,
  UploadResponse,
} from "./types";

const BASE_URL = "http://localhost:8000";

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let detail = `Request failed with status ${response.status}`;
    try {
      const body = await response.json();
      if (body?.detail) {
        detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
      }
    } catch {
      // keep default detail
    }
    throw new Error(detail);
  }
  return response.json() as Promise<T>;
}

export interface UploadMetadata {
  title?: string;
  author?: string;
  subject?: string;
  description?: string;
}

export async function uploadDocument(
  file: File,
  metadata: UploadMetadata
): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);

  if (metadata.title) formData.append("title", metadata.title);
  if (metadata.author) formData.append("author", metadata.author);
  if (metadata.subject) formData.append("subject", metadata.subject);
  if (metadata.description) formData.append("description", metadata.description);

  const response = await fetch(`${BASE_URL}/api/documents/upload`, {
    method: "POST",
    body: formData,
  });

  return handleResponse<UploadResponse>(response);
}

export async function listDocuments(): Promise<DocumentListResponse> {
  const response = await fetch(`${BASE_URL}/api/documents/`);
  return handleResponse<DocumentListResponse>(response);
}

export async function getDocument(documentId: string): Promise<DocumentDetailResponse> {
  const response = await fetch(`${BASE_URL}/api/documents/${documentId}`);
  return handleResponse<DocumentDetailResponse>(response);
}

export async function deleteDocument(documentId: string): Promise<DeleteResponse> {
  const response = await fetch(`${BASE_URL}/api/documents/${documentId}`, {
    method: "DELETE",
  });
  return handleResponse<DeleteResponse>(response);
}

export async function askQuestion(question: string): Promise<ChatResponse> {
  const response = await fetch(`${BASE_URL}/api/chat/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  return handleResponse<ChatResponse>(response);
}
