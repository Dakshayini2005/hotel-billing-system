import { getRejects, useLoad } from "../services/api.js";

export default function Rejects() {
  const { data, error, loading } = useLoad(getRejects);

  if (loading) return <p>Loading…</p>;
  if (error) return <p className="message error">{error}</p>;

  return (
    <>
      <div className="toolbar">
        <a className="button" href="/api/download/rejects" download>
          Download CSV
        </a>
      </div>
      {data.length === 0 ? (
        <p className="card">No rejected records.</p>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>File</th>
                <th className="num">CSV line</th>
                <th>Booking ID</th>
                <th>Rejection reason</th>
              </tr>
            </thead>
            <tbody>
              {data.map((row, index) => (
                <tr key={index}>
                  <td>{row.source_file}</td>
                  <td className="num">{row.line_number}</td>
                  <td>{row.booking_id || "—"}</td>
                  <td className="wrap">{row.reason}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}
