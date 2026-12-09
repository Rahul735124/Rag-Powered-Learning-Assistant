import { useRef, useState } from "react";
import { uploadDocument } from "../api/client";
import type { UploadResponse } from "../api/types";

interface Props {
  onUploaded: () => void;
}

export default function UploadPanel({ onUploaded }: Props) {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [author, setAuthor] = useState("");
  const [subject, setSubject] = useState("");
  const [description, setDescription] = useState("");
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<UploadResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!file) {
      setError("Please choose a PDF, DOCX or TXT file first.");
      return;
    }

    setUploading(true);
    setError(null);
    setResult(null);

    try {
      const response = await uploadDocument(file, { title, author, subject, description });
      setResult(response);
      setFile(null);
      setTitle("");
      setAuthor("");
      setSubject("");
      setDescription("");
      if (fileInputRef.current) fileInputRef.current.value = "";
      onUploaded();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <section className="panel">
      <h2>Upload Document</h2>
      <form onSubmit={handleSubmit} className="upload-form">
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx,.txt"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
        />
        <div className="field-row">
          <input
            type="text"
            placeholder="Title (optional)"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
          />
          <input
            type="text"
            placeholder="Author (optional)"
            value={author}
            onChange={(e) => setAuthor(e.target.value)}
          />
        </div>
        <input
          type="text"
          placeholder="Subject (optional)"
          value={subject}
          onChange={(e) => setSubject(e.target.value)}
        />
        <textarea
          placeholder="Description (optional)"
          rows={2}
          value={description}
          onChange={(e) => setDescription(e.target.value)}
        />
        <button type="submit" disabled={uploading}>
          {uploading ? "Processing… (embedding can take a moment)" : "Upload & Process"}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      {result && (
        <div className="upload-result">
          <p className="success">✓ {result.message}</p>
          <ul>
            <li><strong>{result.filename}</strong> ({result.file_type})</li>
            <li>{result.total_chunks} chunks · {result.vector_dimension}-dim vectors</li>
            {result.document_information.word_count != null && (
              <li>{result.document_information.word_count} words</li>
            )}
          </ul>
        </div>
      )}
    </section>
  );
}
