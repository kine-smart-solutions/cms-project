"use client";

import { useState } from "react";

type ContactFormValue = { heading: string; intro?: string | null };

type Status = "idle" | "sending" | "sent" | "error";

export default function ContactForm({ value }: { value: ContactFormValue }) {
  const [status, setStatus] = useState<Status>("idle");
  const [error, setError] = useState("");

  async function onSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setStatus("sending");
    setError("");

    const data = Object.fromEntries(new FormData(event.currentTarget));
    // Posts to this app's own route handler, which forwards to Django over the
    // internal network -- the browser never touches the API directly.
    // Trailing slash matches next.config.mjs trailingSlash: true -- without it
    // this POST eats a 308 redirect on every submit.
    const res = await fetch("/api/contact/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });

    if (res.ok) {
      setStatus("sent");
      return;
    }
    const body = await res.json().catch(() => ({}));
    setError(
      Object.values(body.errors ?? {})
        .flat()
        .join(" ") || "Please check the form and try again."
    );
    setStatus("error");
  }

  if (status === "sent") {
    return (
      <section className="block-contact-form" id="contact">
        <h2>{value.heading}</h2>
        <p className="contact-form__status contact-form__status--success">
          Thanks — your message has been sent.
        </p>
      </section>
    );
  }

  return (
    <section className="block-contact-form" id="contact">
      <h2>{value.heading}</h2>
      {value.intro && <p>{value.intro}</p>}

      <form className="contact-form" onSubmit={onSubmit} noValidate>
        {/* Honeypot: hidden from real visitors via CSS, catches simple bots. */}
        <div className="contact-form__honeypot" aria-hidden="true">
          <label htmlFor="id_honeypot">Leave this field empty</label>
          <input type="text" name="honeypot" id="id_honeypot" tabIndex={-1} autoComplete="off" />
        </div>

        <div className="contact-form__field">
          <label htmlFor="id_name">Name</label>
          <input type="text" name="name" id="id_name" required />
        </div>

        <div className="contact-form__field">
          <label htmlFor="id_email">Email</label>
          <input type="email" name="email" id="id_email" required />
        </div>

        <div className="contact-form__field">
          <label htmlFor="id_phone">Phone (optional)</label>
          <input type="tel" name="phone" id="id_phone" />
        </div>

        <div className="contact-form__field">
          <label htmlFor="id_message">Message</label>
          <textarea name="message" id="id_message" rows={5} required />
        </div>

        <button type="submit" className="btn btn-primary" disabled={status === "sending"}>
          {status === "sending" ? "Sending…" : "Send message"}
        </button>

        {status === "error" && (
          <p className="contact-form__status contact-form__status--error" role="alert">
            {error}
          </p>
        )}
      </form>
    </section>
  );
}
