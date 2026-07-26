"use client";

import { useEffect, useState } from "react";

import type { Notice as NoticeType } from "@/lib/api";

/**
 * Port of the old notices.js: show the active notice once per browser session,
 * not on every page navigation.
 */
export default function Notice({ notice }: { notice: NoticeType }) {
  const [visible, setVisible] = useState(false);
  const storageKey = `notice_dismissed_${notice.id}`;

  useEffect(() => {
    // Read in an effect, not during render: sessionStorage doesn't exist during
    // SSR, and reading it while rendering would mismatch the server output.
    if (!sessionStorage.getItem(storageKey)) setVisible(true);
  }, [storageKey]);

  function dismiss() {
    setVisible(false);
    sessionStorage.setItem(storageKey, "1");
  }

  return (
    <div
      id="site-notice"
      className={`site-notice site-notice--${notice.display_style}${visible ? " is-visible" : ""}`}
      data-notice-id={notice.id}
    >
      <div className="site-notice__box">
        <button
          type="button"
          className="site-notice__close"
          onClick={dismiss}
          aria-label="Dismiss notice"
        >
          &times;
        </button>
        <h3>{notice.title}</h3>
        {/* Editor-authored HTML, already expanded by the API. */}
        <div dangerouslySetInnerHTML={{ __html: notice.body }} />
        {notice.link_url && (
          <a href={notice.link_url} className="btn btn-secondary">
            {notice.link_text}
          </a>
        )}
      </div>
    </div>
  );
}
