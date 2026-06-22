import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
// The web app talks to the FastAPI backend. In dev we proxy /api to it so there
// are no CORS surprises and the frontend can be built against mock mode.
export default defineConfig({
    plugins: [react()],
    server: {
        port: 5173,
        host: true, // listen on all interfaces so a tunnel (localtunnel/ngrok) can reach it
        // Accept tunnel hostnames (leading dot = that domain + all subdomains).
        allowedHosts: [".loca.lt", ".trycloudflare.com", ".ngrok-free.app", ".ngrok.io", ".serveo.net"],
        proxy: {
            "/api": {
                // Port 8000 is in a Windows reserved/excluded range on some machines — we use 8200.
                target: "http://127.0.0.1:8200",
                changeOrigin: true,
            },
            "/health": { target: "http://127.0.0.1:8200", changeOrigin: true },
        },
    },
});
