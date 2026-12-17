import { useState } from "react";
import MetricCard from "../components/MetricCard.jsx";
import { errorMessage, uploadCsv } from "../services/api.js";

export default function ProcessCsv() {
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  function chooseFile(event) {
    setFile(event.target.files[0] || null);
    setResult(null);
    setError("");
  }

  async function processFile(event) {
    event.preventDefault();
    if (!file) return setError("Please choose a CSV file first.");
    setBusy(true);
    setError("");
    setResult(null);
    try {
      setResult(await uploadCsv(file));
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <form className="card upload" onSubmit={processFile}>
        <label htmlFor="csv">Hotel stays CSV file</label>
        <input id="csv" type="file" accept=".csv" onChange={chooseFile} disabled={busy} />
        <p className="muted">{file ? `Selected: ${file.name}` : "No file selected"}</p>
        <button className="button" disabled={busy}>
          {busy ? "Processing…" : "Process"}
        </button>
        {busy && <span className="spinner" role="status" aria-label="Processing" />}
      </form>

      {error && <p className="message error" role="alert">{error}</p>}

      {result && (
        <>
          <p className="message success" role="status">
            Processed {result.filename}. See “Bills” and “Rejected Records” for details.
          </p>
          <div className="metrics">
            <MetricCard label="Valid bookings" value={result.valid_count} />
            <MetricCard label="Rejected records" value={result.rejected_count} />
          </div>
        </>
      )}
    </>
  );
}
