import { headers } from "next/headers";

// Internal Docker network. Django's /api/ is deliberately not exposed through
// Caddy, so this is the only way in.
const API_BASE = process.env.WAGTAIL_API_BASE ?? "http://web:8000";

export type Theme = {
  primary_color: string;
  secondary_color: string;
  font_family: string;
  logo: string | null;
  favicon: string | null;
};

export type Notice = {
  id: number;
  title: string;
  body: string;
  display_style: "modal" | "banner_top" | "banner_bottom";
  link_url: string;
  link_text: string;
};

export type SiteInfo = {
  schema: string;
  theme: Theme;
  notice: Notice | null;
};

export type Block = { id: string; type: string; value: any };

export type PageData = {
  id: number;
  title: string;
  intro: string;
  body: Block[];
  meta: { type: string; slug: string; seo_title?: string; search_description?: string };
};

/**
 * Which client site this request is for. django-tenants maps it to a schema.
 * Node's fetch ignores an explicit Host header, so it travels as X-Tenant-Host
 * and config/middleware.py swaps it back in (on /api/ paths only).
 */
async function tenantHost(): Promise<string> {
  const h = await headers();
  return h.get("host") ?? "localhost";
}

async function apiFetch(path: string, init: RequestInit = {}): Promise<Response> {
  return fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { "X-Tenant-Host": await tenantHost(), ...(init.headers ?? {}) },
    // Editors expect to see published changes immediately.
    cache: "no-store",
  });
}

export async function getSiteInfo(): Promise<SiteInfo> {
  const res = await apiFetch("/api/v2/site/");
  if (!res.ok) throw new Error(`site info failed: ${res.status}`);
  return res.json();
}

export async function getPageByPath(path: string): Promise<PageData | null> {
  // Wagtail's find endpoint 302s to a detail URL built from the tenant's public
  // hostname, which doesn't resolve inside the Docker network. So read the page
  // id off the Location header and fetch the detail internally instead.
  const found = await apiFetch(
    `/api/v2/pages/find/?html_path=${encodeURIComponent(path)}`,
    { redirect: "manual" }
  );
  const id = found.headers.get("location")?.match(/\/pages\/(\d+)\/?$/)?.[1];
  if (!id) return null;

  const res = await apiFetch(`/api/v2/pages/${id}/?fields=*`);
  if (!res.ok) return null;
  return res.json();
}

export async function submitContactForm(payload: unknown) {
  return apiFetch("/api/v2/contact/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}
