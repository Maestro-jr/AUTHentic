import { browser } from "wxt/browser";

// `defineBackground` is provided as a WXT auto-import global (typed via .wxt/wxt.d.ts).

// Right-click any selected text → "Autopsy this with AUTHentic".
// We stash the selection and open the popup as a small window to dissect it.
export default defineBackground(() => {
  const MENU_ID = "authentic-autopsy";

  browser.runtime.onInstalled.addListener(() => {
    browser.contextMenus.create({
      id: MENU_ID,
      title: 'Autopsy this with AUTHentic 🔬',
      contexts: ["selection"],
    });
  });

  const openAutopsy = async (text: string) => {
    await browser.storage.session.set({ pendingText: text });
    await browser.windows.create({
      url: browser.runtime.getURL("/popup.html"),
      type: "popup",
      width: 440,
      height: 760,
    });
  };

  browser.contextMenus.onClicked.addListener(async (info) => {
    if (info.menuItemId !== MENU_ID || !info.selectionText) return;
    await openAutopsy(info.selectionText);
  });

  // The on-page ⚠️ link badge (content script) asks us to dissect a suspicious link.
  browser.runtime.onMessage.addListener((message: unknown) => {
    const m = message as { type?: string; text?: string } | null;
    if (m?.type === "autopsy" && m.text) {
      void openAutopsy(m.text);
    }
  });
});
