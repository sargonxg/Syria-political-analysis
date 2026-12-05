# Advantage: inspectable atlas, not a generic dashboard

This repository’s value is a **source-qualified research atlas** and a
**complete policy-document case** you can open offline. Charts and maps are
present, but the inspectable unit of work is the retained source text, typed
assertion, omission list and exportable packet — not a KPI strip.

## What you can verify that dashboards usually hide

| Layer | What stays visible here |
| --- | --- |
| Original text | Captured document bytes / UCDP fields stay available for inspection |
| Structure | Paragraph spans, entities and assertions are explicit and reviewable |
| Limits | Draft / unreviewed status, omitted IDs and task byte budgets are recorded |
| Export | Bounded selections and prompts retain citations and qualifications |

Generic political dashboards often collapse those layers into a score, a map
color or an AI summary. This toolkit keeps them separable so a second reader
can reopen the same evidence without trusting a black-box chart.

## First inspectable demo (recommended)

Start with the smoke / policy-case path — it needs no model, cloud account or
live feed:

```sh
python3 -m pip install -e .
bash scripts/demo_policy_case.sh
```

That wrapper runs `ensure_policy_case.py` (builds only when absent) and prints the
local `http.server` command. Open **http://127.0.0.1:8768/**.

Manual equivalent:

```sh
python3 scripts/ensure_policy_case.py
python3 -m http.server 8768 --bind 127.0.0.1 --directory output/policy-case
```

One-shot artifact check:

```sh
python3 scripts/smoke_policy_case.py --output /tmp/policy-case-smoke
```

Details: [Policy-document knowledge case](policy-document-knowledge.md) ·
[Verified tour](TOUR.md).

## What this is not

- Not a live intelligence feed, control map or causal inference engine
- Not a claim of automatic extraction quality or human-reviewed assertions
  where drafts are marked unreviewed
- Not a substitute for reading the underlying source text
