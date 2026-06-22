import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "@webapp/styles/index.css"; // reuse the web app's full theme
import "./popup.css"; // popup-specific sizing on top

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
