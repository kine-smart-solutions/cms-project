// Shows the active notice once per browser session (not on every page nav).
// Works for both modal and banner display styles; identical markup contract
// across every tenant site since it lives in the shared base template.
(function () {
  var el = document.getElementById("site-notice");
  if (!el) return;

  var noticeId = el.dataset.noticeId;
  var storageKey = "notice_dismissed_" + noticeId;

  if (sessionStorage.getItem(storageKey)) return;

  el.classList.add("is-visible");

  var closeBtn = el.querySelector("[data-notice-close]");
  if (closeBtn) {
    closeBtn.addEventListener("click", function () {
      el.classList.remove("is-visible");
      sessionStorage.setItem(storageKey, "1");
    });
  }
})();
