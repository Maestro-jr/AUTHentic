# The Local-Context Brain — Cameroonian Scam Taxonomy

This is AUTHentic's unfair advantage: a curated catalogue of the scams that actually circulate
locally. It is **human-readable markdown on purpose** — anyone (not just engineers) can add a
pattern they were hit with, and the engine improves. The backend's `local_context` service
selects the patterns relevant to an input and injects them into the autopsy prompt.

> Add new patterns at the bottom under the right category. Keep each one short and concrete.
> Real example text is gold — paste the actual scam (with personal details X'd out).

---

## Mobile Money (MoMo / Orange Money) — the #1 category

- **Fake account-suspension / verification alert.** "Your MTN account will be blocked in 2 hours,
  verify here." Goal: PIN + number via a cloned login page. Tell: countdown + lookalike domain.
- **Wrong-transfer reversal.** "I sent 50,000 FCFA to your number by mistake, please send it
  back." There was no transfer; the SMS "confirmation" is faked. Goal: free money from you.
- **Agent / *126# impersonation.** Caller claims to be an MTN/Orange agent "fixing" your account
  and asks you to dial a code or read out a PIN/OTP. Real agents never ask for your PIN or OTP.
- **Cash-out fee / unlock fee.** "Your money is held, pay a small fee to release it." The fee is
  the scam; there is nothing held.

## Prize / lottery / "you've won"
- "You won in the MTN/Orange anniversary draw — pay activation/delivery fee to claim." You never
  entered. Tell: a prize that requires you to pay anything is a scam.

## Jobs, scholarships, NGOs
- **Fake job offer** (often "abroad", "remote", "data entry") requiring a registration/visa/medical
  fee up front. Legit employers do not charge you to be hired.
- **Fake scholarship / grant** ("you've been selected for a $X scholarship, pay processing fee").
- **Fake NGO / aid disbursement** ("COVID/flood relief, register with your MoMo + ID").

## Emotional / impersonation
- **"Your relative had an accident"** call demanding urgent money for hospital. Manufactured panic;
  verify by calling the relative directly on a known number.
- **Hijacked WhatsApp / cloned profile** of a friend or pastor asking for an urgent loan or a
  "verification code you just received" (that code is your own account being stolen).
- **Romance / forex / crypto** "investment" promising guaranteed high returns; recruiter is warm
  and patient, then needs a deposit.

## Delivery / parcel / utility
- "Your parcel is held at customs, pay a clearance fee." / Fake ENEO/Camwater bill or disconnection
  threat with a pay-now link.

---

## Local signals the engine should weigh

- **Money rails:** MTN MoMo, Orange Money; codes like `*126#`, `#150#`; "FCFA / XAF" amounts.
- **Phone format:** Cameroon `+237` then 9 digits; MTN `6[5-9]…`, Orange `6[9...]` ranges.
- **Brands impersonated:** MTN, Orange, ENEO, Camwater, Express Union, banks (Afriland, UBA, BICEC),
  Cameroon government / DGI, universities, well-known NGOs.
- **Bilingual patterns:** scams arrive in **French, English, and Pidgin**, sometimes mixed in one
  message. Output should match the user's language; `simple_mode` may use Pidgin.
- **Lookalike domains:** `mtn-verify.net`, `orange-money-cm.com`, etc. — anything that is *almost*
  the real brand domain but not the official one.
- **Channels:** SMS, WhatsApp, Facebook/Marketplace, email, voice calls, voice notes.

## How it's used
`local_context.py` matches an input against these categories/signals (keyword + indicator based to
start, retrieval/embeddings later) and passes the relevant snippets to the LLM so the dissection
reflects how the scam really plays out *here* — the right brand, the right money rail, the right
"call this real number" advice.
