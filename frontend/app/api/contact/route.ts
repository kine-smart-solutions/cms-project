import { NextResponse } from "next/server";

import { submitContactForm } from "@/lib/api";

/**
 * Browser -> here -> Django, all server-side. Keeps Django's API off the public
 * internet and carries the tenant host through, so each client's submissions
 * land in their own schema.
 */
export async function POST(request: Request) {
  const payload = await request.json().catch(() => null);
  if (!payload) {
    return NextResponse.json({ ok: false, errors: { __all__: ["Invalid JSON."] } }, { status: 400 });
  }

  const res = await submitContactForm(payload);
  const body = await res.json().catch(() => ({ ok: false }));
  return NextResponse.json(body, { status: res.status });
}
