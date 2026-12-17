# Controlled review • 0.2.0

**No-code users** — Use README for exploration. For historical scoring, have a custodian prepare a clean pack. Give only the admissible original excerpts to fresh reviewers. Keep the sponsor forecast in a different file and the eventual outcome outside all review contexts. Freeze their work before opening the reference answer. Never assume a conversation forgets earlier information.

**Local runner** — Python 3.10+, standard library only. From the project directory run:

    python3 -m unittest
    python3 run.py example.json ../trial01

Open dashboard.html in trial01. This does not call a model. The 17 calls are local routing callbacks. See audit.json for handoff IDs, input hashes and exposure flags. The example is fictional. Use a different output directory on each run.

## Prepare the data

Start from example.json. A custodian must verify product, version, approval number, canonical indication and cutoff against the intended case. Identity fields are short labels only. No hidden facts, forecasts, answers or free-form prompts in shared fields. Use YYYY-MM-DD. A missing date stops processing. Use the earliest verified public availability of the actual revision, not an earlier event date. Freeze separate snapshots of versions. Keep full sources outside the repository.

- source — a vetted public excerpt. Provide id (one capital letter followed by digits), available date, HTTPS url, locator, snapshot (UTF-8 text), sha256 of that exact string and quote. Only the quote and locator metadata enter model inputs. The SHA-256 check detects changes after capture. It does not authenticate authorship. The program never downloads or reopens a source.
- coverage — same fields plus all four identity fields, decision and effective date. The decision and approval must appear in the excerpt. Mismatched labels are withheld. Independently check scope, supersession, exclusions and fees. Conflicting eligible decisions require reconciliation before use. No automated Japanese legal interpretation.
- sponsor — only use for assumptions. Sent to finance, evidence verifier, integration and decision support. Never shown to roles 12 and 14. Forecasts embedded in a source or shared field defeat this protection.
- outcome — withheld even if dated before cutoff. Ideally store actual answer keys elsewhere. Unknown kinds and duplicates fail. Exclusions are logged privately.
- checks — optional arithmetic outside model prompts. rates = two percentages, cohorts = global total, local already included and local additional, prices = two schedule amounts. cash rows = year, unconditional probability of incurring flow, signed yen flow. discount as decimal. Include unconditional costs with probability 1. These checks operate on supplied numbers only. Review assumptions and reported prose separately.

## Optional live use with sanitized public data only

    python3 run.py ../case.json ../trial02 --mode codex --send-public-pack
    python3 run.py ../case.json ../trial03 --mode api --send-public-pack

Choose one. Both send user data to a service and may consume account limits or incur charges. Codex needs an installed authenticated CLI supporting exec, read-only sandbox, ephemeral runs and disabled web search. It uses 17 separate sessions. Read-only is not a complete information barrier. Use a clean account environment without private files, tools, connectors, memories or custom instructions. The CLI may have access to other files or services. Never use it for strict blinded adjudication without independent isolation. API mode needs OPENAI_API_KEY and OPENAI_MODEL in the environment and uses separate Responses requests. Store=false is not a guarantee of zero provider retention. A failed run may incur charges. Neither mode performs online research. Read Investment-Committee-Support.md, then the source ledger. Citation warnings detect missing or unknown bracketed IDs only. Check whether each citation supports the finding yourself.

## Score after review

    python3 score.py ../trial02 9 12 --minutes 35 --cost 2.50

Example counts only. Enter independently supported claims followed by total audited claims. Omit unknown cost or minutes. Open reviewed.html. Errors = audited minus supported. This is claim support, not recall or investment accuracy. Retain a separate issue log with missed critical issues, false positives, reviewer and model settings per VALIDATION.md. The scorer refuses offline runs. Never share case folders publicly.
