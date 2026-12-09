import type { DocumentItem } from "../api/types";

interface Props {
  documents: DocumentItem[];
  loading: boolean;
  error: string | null;
  onDelete: (documentId: string) => void;
  onRefresh: () => void;
  deletingId: string | null;
}

export default function DocumentList({
  documents,
  loading,
  error,
  onDelete,
  onRefresh,
  deletingId,
}: Props) {
  return (
    <section className="panel">
      <div className="panel-header">
        <h2>Documents ({documents.length})</h2>
        <button className="secondary" onClick={onRefresh} disabled={loading}>
          {loading ? "Loading…" : "Refresh"}
        </button>
      </div>

      {error && <p className="error">{error}</p>}

      {!loading && documents.length === 0 && !error && (
        <p className="muted">No documents uploaded yet.</p>
      )}

      <ul className="document-list">
        {documents.map((doc) => (
          <li key={doc.document_id} className="document-card">
            <div className="document-info">
              <strong>{doc.title || doc.filename}</strong>
              <span className="muted">
                {doc.filename} · {doc.file_type} · {doc.total_chunks} chunks
                {doc.total_pages != null && ` · ${doc.total_pages} pages`}
              </span>
              {doc.author && <span className="muted">by {doc.author}</span>}
              <span className="muted date">
                {new Date(doc.uploaded_at).toLocaleString()}
              </span>
            </div>
            <button
              className="danger"
              onClick={() => onDelete(doc.document_id)}
              disabled={deletingId === doc.document_id}
            >
              {deletingId === doc.document_id ? "Deleting…" : "Delete"}
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
