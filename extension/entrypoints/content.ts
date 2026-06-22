import { browser } from "wxt/browser";

// `defineContentScript` is a WXT auto-import global.

// Flag the classic phishing tell on any page: a link whose VISIBLE text shows one domain
// but whose href actually points to a different one. Adds a small ⚠️ badge that, when
// clicked, runs an AUTHentic autopsy of the real link.
export default defineContentScript({
  matches: ["<all_urls>"],
  runAt: "document_idle",
  main() {
    const BADGE = "authentic-badge";

    const registrable = (host: string): string =>
      host.toLowerCase().split(".").slice(-2).join(".");

    const domainInText = (text: string): string | null => {
      const m = text.match(/\b([a-z0-9-]+(?:\.[a-z0-9-]+)+)\b/i);
      return m ? registrable(m[1]) : null;
    };

    const flag = (a: HTMLAnchorElement) => {
      if (a.dataset.authenticChecked) return;
      a.dataset.authenticChecked = "1";

      let hrefHost = "";
      try {
        const u = new URL(a.href);
        if (u.protocol !== "http:" && u.protocol !== "https:") return;
        hrefHost = registrable(u.hostname);
      } catch {
        return;
      }

      const shown = domainInText(a.textContent || "");
      if (!shown || shown === hrefHost) return;

      const badge = document.createElement("span");
      badge.className = BADGE;
      badge.textContent = "⚠️";
      badge.title = `AUTHentic: this link shows "${shown}" but goes to "${hrefHost}". Click to dissect it.`;
      badge.style.cssText =
        "cursor:pointer;margin:0 3px;font-size:0.9em;user-select:none;vertical-align:middle;";
      badge.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        browser.runtime.sendMessage({ type: "autopsy", text: a.href });
      });
      a.insertAdjacentElement("afterend", badge);
    };

    const scan = () =>
      document.querySelectorAll<HTMLAnchorElement>("a[href]").forEach(flag);

    scan();

    // Re-scan as the page changes (debounced).
    let timer: ReturnType<typeof setTimeout> | undefined;
    new MutationObserver(() => {
      clearTimeout(timer);
      timer = setTimeout(scan, 600);
    }).observe(document.body, { childList: true, subtree: true });
  },
});
