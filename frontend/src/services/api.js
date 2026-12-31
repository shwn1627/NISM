const BASE = "http://localhost:8000";

export async function analyze({ file, text, url, registrationNo }) {
  const body = new FormData();
  if (file) body.append("file", file);
  body.append("text", text || "");
  body.append("url", url || "");
  body.append("registration_no", registrationNo || "");

  let res;
  try {
    res = await fetch(`${BASE}/analyze/combined`, { method: "POST", body });
  } catch {
    throw new Error("Cannot reach the server. Start the backend on port 8000 and try again.");
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Server returned error ${res.status}.`);
  }
  return res.json();
}

export async function getReport(id) {
  let res;
  try {
    res = await fetch(`${BASE}/reports/${encodeURIComponent(id)}`);
  } catch {
    throw new Error("Cannot reach the server. Start the backend on port 8000 and try again.");
  }
  if (!res.ok) throw new Error("That report was not found.");
  return res.json();
}