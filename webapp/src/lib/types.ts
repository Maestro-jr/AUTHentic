// Mirror of backend/app/schemas/autopsy.py and shared/schema/autopsy.schema.json.
// The backend is the source of truth — keep these in step.

export type Verdict = "SAFE" | "SUSPICIOUS" | "DANGER";
export type ContentType = "text" | "url" | "image" | "audio";
export type Language = "auto" | "en" | "fr" | "pidgin";
export type IndicatorType =
  | "url"
  | "domain"
  | "phone"
  | "email"
  | "account_name"
  | "amount";
export type Urgency = "now" | "if_exposed" | "soon";

export interface AutopsyRequest {
  content: string;
  content_type?: ContentType;
  language?: Language;
  simple_mode?: boolean;
}

export interface PsychologicalTrick {
  name: string;
  explanation: string;
}

export interface AntidoteStep {
  action: string;
  urgency: Urgency;
}

export interface Indicator {
  type: IndicatorType;
  value: string;
  note?: string;
  reported_count?: number;
}

export interface TeachBack {
  question: string;
  answer: string;
}

export interface ShareCard {
  headline: string;
  one_liner: string;
  top_tricks: string[];
}

export interface AutopsyMeta {
  model: string;
  language: string;
  latency_ms: number;
  schema_version: string;
  mock: boolean;
}

export interface Autopsy {
  verdict: Verdict;
  confidence: number;
  confidence_note?: string;
  cause_of_death: string;
  murder_weapon?: string;
  motive?: string;
  psychological_tricks: PsychologicalTrick[];
  time_of_death: string[];
  scammers_script: string[];
  antidote: AntidoteStep[];
  indicators: Indicator[];
  explain_simple?: string;
  teach_back?: TeachBack | null;
  share_card?: ShareCard | null;
  meta: AutopsyMeta;
}
