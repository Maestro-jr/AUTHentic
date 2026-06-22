import { useRef, useState } from "react";
import type { ContentType, Language } from "../lib/types";

export interface SubmitOpts {
  language: Language;
  simpleMode: boolean;
  contentType: ContentType;
}

interface Props {
  onSubmit: (content: string, opts: SubmitOpts) => void;
  loading: boolean;
  initialContent?: string;
}

const SAMPLES = [
  "Dear customer, your MTN account will be blocked in 2 hours. Verify now at http://mtn-verify.net/login to avoid losing your number.",
  "Felicitations! Vous avez gagne 2,000,000 FCFA dans le tirage Orange. Payez 5000 FCFA de frais pour reclamer votre prix.",
  "Hi, I sent 50,000 FCFA to your MoMo by mistake. Please send it back to 6XX XXX XXX, I have my family waiting.",
];

interface Attachment {
  dataUrl: string;
  name: string;
  kind: "image" | "audio";
}

function readAsDataUrl(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const r = new FileReader();
    r.onload = () => resolve(String(r.result));
    r.onerror = () => reject(r.error);
    r.readAsDataURL(file);
  });
}

export function PasteBox({ onSubmit, loading, initialContent = "" }: Props) {
  const [content, setContent] = useState(initialContent);
  const [language, setLanguage] = useState<Language>("auto");
  const [simpleMode, setSimpleMode] = useState(false);
  const [attachment, setAttachment] = useState<Attachment | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  const onFile = async (file: File | undefined) => {
    if (!file) return;
    const kind: "image" | "audio" = file.type.startsWith("audio") ? "audio" : "image";
    setAttachment({ dataUrl: await readAsDataUrl(file), name: file.name, kind });
  };

  const clearAttachment = () => {
    setAttachment(null);
    if (fileRef.current) fileRef.current.value = "";
  };

  const canSubmit = !loading && (attachment ? true : content.trim().length > 0);

  const submit = () => {
    if (!canSubmit) return;
    if (attachment) {
      onSubmit(attachment.dataUrl, { language, simpleMode, contentType: attachment.kind });
    } else {
      onSubmit(content.trim(), { language, simpleMode, contentType: "text" });
    }
  };

  return (
    <section className="pastebox">
      {attachment ? (
        <div className="attachment">
          {attachment.kind === "image" ? (
            <img className="attachment__preview" src={attachment.dataUrl} alt={attachment.name} />
          ) : (
            <span className="attachment__icon">🎧</span>
          )}
          <span className="attachment__name">{attachment.name}</span>
          <button className="attachment__remove" onClick={clearAttachment} aria-label="Remove">
            ✕
          </button>
        </div>
      ) : (
        <textarea
          className="pastebox__input"
          placeholder="Paste the suspicious message, link, email or SMS here…"
          value={content}
          onChange={(e) => setContent(e.target.value)}
          onKeyDown={(e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === "Enter") submit();
          }}
          rows={6}
          autoFocus
        />
      )}

      <div className="pastebox__controls">
        <div className="pastebox__options">
          <label className="select">
            <span>Answer in</span>
            <select value={language} onChange={(e) => setLanguage(e.target.value as Language)}>
              <option value="auto">Same language</option>
              <option value="en">English</option>
              <option value="fr">Français</option>
              <option value="pidgin">Pidgin</option>
            </select>
          </label>

          <label className="toggle" title="Explain it to my mother — simplest possible language">
            <input
              type="checkbox"
              checked={simpleMode}
              onChange={(e) => setSimpleMode(e.target.checked)}
            />
            <span>Explain it simply</span>
          </label>

          <button
            className="iconbtn"
            onClick={() => fileRef.current?.click()}
            disabled={loading}
            title="Attach a screenshot or a scam voice note"
          >
            📎 Image / voice note
          </button>
          <input
            ref={fileRef}
            type="file"
            accept="image/*,audio/*"
            hidden
            onChange={(e) => onFile(e.target.files?.[0])}
          />
        </div>

        <button className="btn btn--primary" onClick={submit} disabled={!canSubmit}>
          {loading ? "Dissecting…" : "Run the autopsy"}
        </button>
      </div>

      {!content && !attachment && (
        <div className="pastebox__samples">
          <span className="pastebox__samples-label">Or try one:</span>
          {SAMPLES.map((s, i) => (
            <button key={i} className="chip" onClick={() => setContent(s)} disabled={loading}>
              Example {i + 1}
            </button>
          ))}
        </div>
      )}
    </section>
  );
}
