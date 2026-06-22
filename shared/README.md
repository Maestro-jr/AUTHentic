# shared — the autopsy contract

Language-neutral definition of the autopsy shape, so the web app and extension never drift from
the backend.

- [`schema/autopsy.schema.json`](schema/autopsy.schema.json) — JSON Schema mirror of the backend
  Pydantic model (`backend/app/schemas/autopsy.py`).

**Workflow:** change `backend/app/schemas/autopsy.py` first (source of truth), then update this
JSON schema, then regenerate/update TypeScript types for the clients. The human-readable spec is
[`../docs/AUTOPSY_SCHEMA.md`](../docs/AUTOPSY_SCHEMA.md).

> TS type generation (`json-schema-to-typescript`) gets wired up when the web app lands (M1).
