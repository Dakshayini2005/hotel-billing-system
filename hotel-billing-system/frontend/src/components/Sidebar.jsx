const NAV_ICONS = {
  Dashboard: "⌂",
  "Process CSV": "↑",
  Bills: "▤",
  "Rejected Records": "!",
};

export default function Sidebar({ pages, current, onSelect }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark" aria-hidden="true">K</div>
        <div className="brand-name">
          KRIMSON<span>Hotel Billing</span>
        </div>
      </div>
      <p className="nav-label">Workspace</p>
      <nav aria-label="Main navigation">
        {pages.map((page) => (
          <button
            key={page}
            type="button"
            className={page === current ? "active" : ""}
            aria-current={page === current ? "page" : undefined}
            onClick={() => onSelect(page)}
          >
            <span className="nav-icon" aria-hidden="true">{NAV_ICONS[page]}</span>
            {page}
          </button>
        ))}
      </nav>
      <div className="sidebar-footer">
        <span className="status-dot" aria-hidden="true" />
        <span>Billing workspace</span>
      </div>
    </aside>
  );
}
