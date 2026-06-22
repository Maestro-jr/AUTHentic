import { useEffect, useState } from "react";
import { browser } from "wxt/browser";
import { PasteBox, type SubmitOpts } from "@webapp/components/PasteBox";
import { VerdictBanner } from "@webapp/components/VerdictBanner";
import { AutopsyReport } from "@webapp/components/AutopsyReport";
import { requestAutopsy } from "@webapp/lib/api";
import type { Autopsy } from "@webapp/lib/types";

export default function App() {
  const [autopsy, setAutopsy] = useState<Autopsy | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [prefill, setPrefill] = useState("");

  const run = async (content: string, opts: SubmitOpts) => {
    setLoading(true);
    setError(null);
    setAutopsy(null);
    try {
      setAutopsy(
        await requestAutopsy({
          content,
          content_type: opts.contentType,
          language: opts.language,
          simple_mode: opts.simpleMode,
        }),
      );
    } catch (e) {
      setError(e instanceof Error ? e.message : "Couldn't reach the AUTHentic engine.");
    } finally {
      setLoading(false);
    }
  };

  // If opened via the right-click "Autopsy this selection", grab the text and dissect it.
  useEffect(() => {
    (async () => {
      try {
        const { pendingText } = (await browser.storage.session.get("pendingText")) as {
          pendingText?: string;
        };
        if (pendingText) {
          await browser.storage.session.remove("pendingText");
          setPrefill(pendingText);
          run(pendingText, { language: "auto", simpleMode: false, contentType: "text" });
        }
      } catch {
        /* no pending selection — normal popup open */
      }
    })();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="app">
      <header className="app__header">
        <div className="brand">
          <span className="brand__mark">🔬</span>
          <div>
            <h1 className="brand__name">AUTHentic</h1>
            <p className="brand__tag">Scam Autopsy</p>
          </div>
        </div>
      </header>

      <main className="app__main">
        <p className="lede">Paste a scam — or right-click any text and choose “Autopsy this”.</p>

        <PasteBox onSubmit={run} loading={loading} initialContent={prefill} />

        {loading && (
          <div className="loading">
            <div className="loading__spinner" aria-hidden />
            <span>Dissecting…</span>
          </div>
        )}

        {error && (
          <div className="error" role="alert">
            <strong>Couldn&apos;t complete the autopsy.</strong>
            <span>{error}</span>
            <small>Make sure the AUTHentic backend is running (see the extension README).</small>
          </div>
        )}

        {autopsy && !loading && (
          <div className="result">
            <VerdictBanner
              verdict={autopsy.verdict}
              confidence={autopsy.confidence}
              note={autopsy.confidence_note}
            />
            <AutopsyReport autopsy={autopsy} />
          </div>
        )}
      </main>
    </div>
  );
}
