// Dependency-free shareable autopsy card: build an SVG, rasterize to PNG, download.
// The card is the viral growth mechanic — a mini-advert that also protects the receiver.

import type { Autopsy, Verdict } from "./types";

const COLORS: Record<Verdict, { accent: string; chip: string }> = {
  SAFE: { accent: "#22c55e", chip: "#0e2a1a" },
  SUSPICIOUS: { accent: "#f59e0b", chip: "#2a2008" },
  DANGER: { accent: "#ef4444", chip: "#2a0f12" },
};

const SIZE = 1080;

function esc(s: string): string {
  return s.replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c] as string,
  );
}

// Rough word-wrap for SVG <text>; avgChar approximates glyph width at the given font size.
function wrap(text: string, maxChars: number, maxLines: number): string[] {
  const words = text.split(/\s+/);
  const lines: string[] = [];
  let line = "";
  for (const w of words) {
    if ((line + " " + w).trim().length > maxChars) {
      if (line) lines.push(line.trim());
      line = w;
    } else {
      line = (line + " " + w).trim();
    }
    if (lines.length === maxLines - 1 && line.length > maxChars) break;
  }
  if (line) lines.push(line.trim());
  if (lines.length > maxLines) {
    lines.length = maxLines;
    lines[maxLines - 1] = lines[maxLines - 1].replace(/.{1}$/, "…");
  }
  return lines;
}

export function buildCardSVG(a: Autopsy): string {
  const card = a.share_card ?? {
    headline: `${a.verdict} — ${a.cause_of_death}`,
    one_liner: a.motive || a.cause_of_death,
    top_tricks: a.psychological_tricks.slice(0, 3).map((t) => t.name),
  };
  const { accent } = COLORS[a.verdict];

  const headlineLines = wrap(card.headline, 26, 2);
  const linerLines = wrap(card.one_liner, 38, 3);

  const headlineTspans = headlineLines
    .map((l, i) => `<tspan x="80" dy="${i === 0 ? 0 : 84}">${esc(l)}</tspan>`)
    .join("");
  const linerTspans = linerLines
    .map((l, i) => `<tspan x="80" dy="${i === 0 ? 0 : 52}">${esc(l)}</tspan>`)
    .join("");

  let cx = 80;
  const chips = (card.top_tricks ?? [])
    .slice(0, 4)
    .map((t) => {
      const w = 40 + t.length * 22;
      const g = `<g>
        <rect x="${cx}" y="800" rx="26" ry="26" width="${w}" height="52" fill="${accent}" opacity="0.18"/>
        <text x="${cx + w / 2}" y="834" fill="${accent}" font-size="26" font-weight="700" text-anchor="middle">${esc(t)}</text>
      </g>`;
      cx += w + 16;
      return g;
    })
    .join("");

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${SIZE}" height="${SIZE}" viewBox="0 0 ${SIZE} ${SIZE}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b0f14"/>
      <stop offset="1" stop-color="#161e2b"/>
    </linearGradient>
  </defs>
  <rect width="${SIZE}" height="${SIZE}" fill="url(#bg)"/>
  <rect x="0" y="0" width="14" height="${SIZE}" fill="${accent}"/>
  <text x="80" y="120" fill="#5eead4" font-size="34" font-weight="800" font-family="sans-serif">🔬 AUTHentic</text>
  <text x="80" y="160" fill="#9bacbf" font-size="24" font-family="sans-serif">The Scam Autopsy Engine</text>

  <rect x="80" y="220" rx="16" ry="16" width="${a.verdict.length * 34 + 80}" height="80" fill="${accent}"/>
  <text x="${120 + (a.verdict.length * 34) / 2}" y="276" fill="#04140f" font-size="44" font-weight="900" text-anchor="middle" font-family="sans-serif">${a.verdict}</text>
  <text x="${80 + a.verdict.length * 34 + 110}" y="276" fill="#e7edf3" font-size="40" font-weight="700" font-family="sans-serif">${a.confidence}% sure</text>

  <text x="80" y="420" fill="#ffffff" font-size="68" font-weight="900" font-family="sans-serif">${headlineTspans}</text>
  <text x="80" y="640" fill="#cdd8e3" font-size="40" font-family="sans-serif">${linerTspans}</text>

  <text x="80" y="770" fill="#6b7c90" font-size="24" font-weight="700" font-family="sans-serif" letter-spacing="2">HOW IT TRICKS YOU</text>
  ${chips}

  <line x1="80" y1="950" x2="1000" y2="950" stroke="#25303f" stroke-width="2"/>
  <text x="80" y="1010" fill="#9bacbf" font-size="26" font-family="sans-serif">Paste a scam. Learn how it works. Get harder to fool.</text>
</svg>`;
}

export async function downloadCardPng(a: Autopsy): Promise<void> {
  const svg = buildCardSVG(a);
  const blob = new Blob([svg], { type: "image/svg+xml;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  try {
    const img = new Image();
    img.crossOrigin = "anonymous";
    await new Promise<void>((resolve, reject) => {
      img.onload = () => resolve();
      img.onerror = () => reject(new Error("Could not render the card image."));
      img.src = url;
    });
    const canvas = document.createElement("canvas");
    canvas.width = SIZE;
    canvas.height = SIZE;
    const ctx = canvas.getContext("2d");
    if (!ctx) throw new Error("Canvas not supported.");
    ctx.drawImage(img, 0, 0, SIZE, SIZE);
    const pngBlob = await new Promise<Blob | null>((res) => canvas.toBlob(res, "image/png"));
    if (!pngBlob) throw new Error("Could not export PNG.");
    const a2 = document.createElement("a");
    a2.href = URL.createObjectURL(pngBlob);
    a2.download = `authentic-autopsy-${a.verdict.toLowerCase()}.png`;
    a2.click();
    URL.revokeObjectURL(a2.href);
  } finally {
    URL.revokeObjectURL(url);
  }
}
