const METRIC_ICONS = {
  "Valid bookings": "✓",
  "Total nights": "◷",
  "Taxable amount": "₹",
  "Total GST": "%",
  "Total billed": "↗",
  "Rejected records": "!",
};

export default function MetricCard({ label, value }) {
  return (
    <div className="metric">
      <div className="metric-top">
        <div className="metric-label">{label}</div>
        <span className="metric-icon" aria-hidden="true">{METRIC_ICONS[label] || "•"}</span>
      </div>
      <div className="metric-value">{value}</div>
    </div>
  );
}
