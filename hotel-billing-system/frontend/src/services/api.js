import axios from "axios";
import { useEffect, useState } from "react";

const api = axios.create({ baseURL: "/api", timeout: 30000 });

export const getSummary = () => api.get("/summary").then((r) => r.data);
export const getBills = (params) => api.get("/bills", { params }).then((r) => r.data);
export const getRejects = () => api.get("/rejects").then((r) => r.data);

export function uploadCsv(file) {
  const form = new FormData();
  form.append("file", file);
  return api.post("/upload", form).then((r) => r.data);
}

export function errorMessage(error) {
  const detail = error.response?.data?.detail;
  if (typeof detail === "string") return detail;
  return "Cannot reach the server. Check that the backend is running on port 8000.";
}

/* Small helper for "load data, show loading, show error". */
export function useLoad(loader, dependencies = []) {
  const [state, setState] = useState({ data: null, error: "", loading: true });

  useEffect(() => {
    let active = true; // ignore replies to an older request
    setState((old) => ({ ...old, error: "", loading: true }));
    loader()
      .then((data) => active && setState({ data, error: "", loading: false }))
      .catch((e) => active && setState({ data: null, error: errorMessage(e), loading: false }));
    return () => {
      active = false;
    };
  }, dependencies);

  return state;
}
