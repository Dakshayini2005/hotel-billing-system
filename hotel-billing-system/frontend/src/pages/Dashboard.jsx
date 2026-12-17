import MetricCard from "../components/MetricCard.jsx";
import { getSummary, useLoad } from "../services/api.js";
import { rupees } from "../services/format.js";

export default function Dashboard({ onNavigate }) {
  const { data, error, loading } = useLoad(getSummary);

  if (loading) return <p>Loading…</p>;
  if (error) return <p className="message error">{error}</p>;

  const { totals, properties } = data;

  return (
    <>
      <section className="dashboard-banner" aria-label="Get started">
        <div>
          <p className="banner-eyebrow">Good business starts with a clear picture</p>
          <h2>Every stay, accounted for.</h2>
          <p>Process your latest stays file to keep bills and property totals up to date.</p>
        </div>
        <button className="banner-button" type="button" onClick={() => onNavigate("Process CSV")}>
          Process a CSV <span aria-hidden="true">→</span>
        </button>
      </section>
      <div className="metrics">
        <MetricCard label="Valid bookings" value={totals.bookings} />
        <MetricCard label="Total nights" value={totals.nights} />
        <MetricCard label="Taxable amount" value={rupees(totals.taxable_paise)} />
        <MetricCard label="Total GST" value={rupees(totals.gst_paise)} />
        <MetricCard label="Total billed" value={rupees(totals.total_paise)} />
      </div>

      <h2>Property-wise totals</h2>
      {properties.length === 0 ? (
        <p className="card">No bills yet. Open “Process CSV” to upload a file.</p>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Property</th>
                <th className="num">Bookings</th>
                <th className="num">Nights</th>
                <th className="num">Taxable</th>
                <th className="num">GST</th>
                <th className="num">Round-off</th>
                <th className="num">Billed</th>
              </tr>
            </thead>
            <tbody>
              {properties.map((row) => (
                <tr key={row.property}>
                  <td>{row.property || "(blank)"}</td>
                  <td className="num">{row.bookings}</td>
                  <td className="num">{row.nights}</td>
                  <td className="num">{rupees(row.taxable_paise)}</td>
                  <td className="num">{rupees(row.gst_paise)}</td>
                  <td className="num">{rupees(row.round_off_paise)}</td>
                  <td className="num">{rupees(row.total_paise)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}
