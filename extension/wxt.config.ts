import { defineConfig } from "wxt";
import { resolve } from "node:path";

// AUTHentic browser extension. Reuses the web app's React components and the shared
// autopsy types via the @webapp alias, and talks to the backend directly (no dev proxy),
// so VITE_API_BASE must be an absolute URL.
const API_BASE = process.env.VITE_API_BASE ?? "http://127.0.0.1:8200";

export default defineConfig({
  modules: ["@wxt-dev/module-react"],
  manifest: {
    name: "AUTHentic — Scam Autopsy",
    description:
      "Paste or right-click a suspicious message to get a 3-second forensic scam autopsy.",
    permissions: ["contextMenus", "storage"],
    host_permissions: ["http://127.0.0.1:8200/*", "http://localhost:8200/*"],
    action: { default_title: "AUTHentic — paste a scam to dissect it" },
  },
  vite: () => ({
    define: {
      "import.meta.env.VITE_API_BASE": JSON.stringify(API_BASE),
    },
    resolve: {
      alias: {
        "@webapp": resolve(__dirname, "../webapp/src"),
      },
    },
  }),
});
