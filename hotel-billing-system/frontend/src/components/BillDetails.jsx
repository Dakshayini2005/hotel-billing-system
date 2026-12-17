import { useEffect } from "react";
import { rupees } from "../services/format.js";

export default function BillDetails({ bill, onClose }) {
  useEffect(() => {
    const onKey = (event) => event.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const rows = [
    ["Property", bill.property],
    ["Guest", bill.guest],
    ["Room type", bill.room_type],
    ["Check-in", bill.check_in],
    ["Check-out", bill.check_out],
    ["Nights", bill.nights],
    ["Rate per night", rupees(bill.rate_paise)],
    ["Discount", `${bill.discount_pct}%`],
    ["Room charge", rupees(bill.room_charge_paise)],
    [`Room GST (${bill.gst_pct}%)`, rupees(bill.room_gst_paise)],
    ["Extras", rupees(bill.extras_paise)],
    ["Extras GST (5%)", rupees(bill.extras_gst_paise)],
    ["Before rounding", rupees(bill.amount_before_rounding_paise)],
    ["Round-off", rupees(bill.round_off_paise)],
    ["Final amount", rupees(bill.total_paise)],
  ];

  return (
    <div className="overlay" onClick={onClose}>
      <div className="card dialog" role="dialog" aria-modal="true" onClick={(e) => e.stopPropagation()}>
        <h2>Bill {bill.booking_id}</h2>
        <dl>
          {rows.map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
        <button className="button" onClick={onClose} autoFocus>
          Close
        </button>
      </div>
    </div>
  );
}
