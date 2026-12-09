import { useCallback, useEffect, useMemo, useState } from "react";
import "./App.css";
import { deleteDocument, listDocuments } from "./api/client";
import type { DocumentItem } from "./api/types";
import UploadPanel from "./components/UploadPanel";
import DocumentList from "./components/DocumentList";
import ChatPanel from "./components/ChatPanel";

export default function App() {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [listError, setListError] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const refreshDocuments = useCallback(async () => {
    setLoading(true);
    setListError(null);
    try {
      const response = await listDocuments();
      setDocuments(response.documents);
    } catch (err) {
      setListError(
        err instanceof Error
          ? err.message
          : "Unable to load documents. Is the backend running on port 8000?"
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshDocuments();
  }, [refreshDocuments]);

  const handleDelete = async (documentId: string) => {
    if (!window.confirm("Delete this document, its vectors and metadata?")) return;

    setDeletingId(documentId);
    try {
      await deleteDocument(documentId);
      setDocuments((prev) => prev.filter((doc) => doc.document_id !== documentId));
    } catch (err) {
      alert(err instanceof Error ? err.message : "Delete failed.");
    } finally {
      setDeletingId(null);
    }
  };

  const documentTitles = useMemo(() => {
    const map: Record<string, string> = {};
    for (const doc of documents) {
      map[doc.document_id] = doc.title || doc.filename;
    }
    return map;
  }, [documents]);

  return (
    <div className="app">
      <header>
        <h1>RAG Document Q&amp;A</h1>
        <p className="muted">Upload documents, then ask questions about them.</p>
      </header>

      <main>
        <div className="left-column">
          <UploadPanel onUploaded={refreshDocuments} />
          <DocumentList
            documents={documents}
            loading={loading}
            error={listError}
            onDelete={handleDelete}
            onRefresh={refreshDocuments}
            deletingId={deletingId}
          />
        </div>

        <div className="right-column">
          <ChatPanel documentTitles={documentTitles} />
        </div>
      </main>
    </div>
  );
}
