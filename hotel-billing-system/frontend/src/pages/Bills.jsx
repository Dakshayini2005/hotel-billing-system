import { useCallback, useState } from "react";
import BillDetails from "../components/BillDetails.jsx";
import { getBills, getSummary, useLoad } from "../services/api.js";
import { rupees } from "../services/format.js";

const ALL = "__all__";

export default function Bills() {
  const [search, setSearch] = useState("");
  const [property, setProperty] = useState(ALL);
  const [selected, setSelected] = useState(null);
  const close = useCallback(() => setSelected(null), []);

  const summary = useLoad(getSummary);
  const { data: bills, error, loading } = useLoad(
    () => getBills({ search, property: property === ALL ? undefined : property }),
    [search, property]
  );

  return (
    <>
      <div className="toolbar">
        <input
          type="search"
          placeholder="Search by booking ID"
          aria-label="Search by booking ID"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <select aria-label="Filter by property" value={property} onChange={(e) => setProperty(e.target.value)}>
          <option value={ALL}>All properties</option>
          {summary.data?.properties.map((row) => (
            <option key={row.property} value={row.property}>
              {row.property || "(blank)"}
            </option>
          ))}
        </select>
        <a className="button" href="/api/download/bills" download>
          Download JSON
        </a>
      </div>

      {error && <p className="message error">{error}</p>}
      {loading && !bills && <p>Loading…</p>}
      {bills && bills.length === 0 && <p className="card">No bills found.</p>}

      {bills && bills.length > 0 && (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Booking ID</th>
                <th>Property</th>
                <th>Guest</th>
                <th className="num">Nights</th>
                <th className="num">Room charge</th>
                <th className="num">GST</th>
                <th className="num">Extras</th>
                <th className="num">Final amount</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {bills.map((bill) => (
                <tr key={bill.booking_id}>
                  <td>{bill.booking_id}</td>
                  <td>{bill.property || "(blank)"}</td>
                  <td>{bill.guest}</td>
                  <td className="num">{bill.nights}</td>
                  <td className="num">{rupees(bill.room_charge_paise)}</td>
                  <td className="num">{rupees(bill.room_gst_paise + bill.extras_gst_paise)}</td>
                  <td className="num">{rupees(bill.extras_paise)}</td>
                  <td className="num">{rupees(bill.total_paise)}</td>
                  <td>
                    <button className="link" onClick={() => setSelected(bill)}>
                      View
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {selected && <BillDetails bill={selected} onClose={close} />}
    </>
  );
}
