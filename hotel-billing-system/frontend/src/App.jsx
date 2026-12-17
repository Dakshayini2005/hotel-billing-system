import { useState } from "react";
import Sidebar from "./components/Sidebar.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import ProcessCsv from "./pages/ProcessCsv.jsx";
import Bills from "./pages/Bills.jsx";
import Rejects from "./pages/Rejects.jsx";

const PAGES = {
  Dashboard: Dashboard,
  "Process CSV": ProcessCsv,
  Bills: Bills,
  "Rejected Records": Rejects,
};

const DESCRIPTIONS = {
  Dashboard: "A clear view of your hotel billing performance.",
  "Process CSV": "Upload a stays file and review the billing results.",
  Bills: "Search, review, and download processed booking bills.",
  "Rejected Records": "Review records that need attention and download details.",
};

export default function App() {
  const [current, setCurrent] = useState("Dashboard");
  const Page = PAGES[current];
  const today = new Date();
  const localDate = [
    today.getFullYear(),
    String(today.getMonth() + 1).padStart(2, "0"),
    String(today.getDate()).padStart(2, "0"),
  ].join("-");

  return (
    <div className="layout">
      <Sidebar pages={Object.keys(PAGES)} current={current} onSelect={setCurrent} />
      <main className="content">
        <header className="page-heading">
          <div>
            <p className="eyebrow">Hotel billing · Operations</p>
            <h1>{current}</h1>
            <p className="page-description">{DESCRIPTIONS[current]}</p>
          </div>
          <time className="today-chip" dateTime={localDate}>
            {new Intl.DateTimeFormat("en-IN", {
              day: "numeric",
              month: "short",
              year: "numeric",
            }).format(today)}
          </time>
        </header>
        <Page onNavigate={setCurrent} />
      </main>
    </div>
  );
}
