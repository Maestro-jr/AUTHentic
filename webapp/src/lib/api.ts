import type { Autopsy, AutopsyRequest } from "./types";

// Dev proxies /api to the FastAPI backend (see vite.config.ts).
const BASE = import.meta.env.VITE_API_BASE ?? "";

export async function requestAutopsy(req: AutopsyRequest): Promise<Autopsy> {
  const res = await fetch(`${BASE}/api/v1/autopsy`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      content_type: "text",
      language: "auto",
      simple_mode: false,
      ...req,
    }),
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body?.detail) detail = String(body.detail);
    } catch {
      /* keep default */
    }
    throw new Error(detail);
  }

  return (await res.json()) as Autopsy;
}

export async function reportScam(
  indicators: Autopsy["indicators"],
  verdict: Autopsy["verdict"],
): Promise<{ recorded: number; message: string }> {
  const res = await fetch(`${BASE}/api/v1/report`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ indicators, verdict }),
  });
  if (!res.ok) throw new Error(`Report failed (${res.status})`);
  return (await res.json()) as { recorded: number; message: string };
}

export interface Health {
  status: string;
  version: string;
  mode: "mock" | "live";
  model: string;
}

export async function getHealth(): Promise<Health | null> {
  try {
    const res = await fetch(`${BASE}/health`);
    if (!res.ok) return null;
    return (await res.json()) as Health;
  } catch {
    return null;
  }
}
