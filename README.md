# J-MedTech DD • Japan medical device investment diligence

**New experimental model portability:** [connect Claude, Gemini or compatible hosted/local models](experimental/dynamic-dd/MODEL_PORTABILITY.md). Existing Codex workflow is preserved. Offline tests only; live endpoints are unvalidated.

**Volunteer testers:** [Live validation guide](experimental/dynamic-dd/LIVE_VALIDATION.md) · [Feedback form](experimental/dynamic-dd/VALIDATION_FEEDBACK.md).

## Experimental risk-scalable DD architecture

A separate [dynamic DD pilot](experimental/dynamic-dd/README.md) retains three core roles and activates additional specialists only when risk or complexity justifies them. It includes reusable skills, explicit routing and configurable estimated budget safeguards. Run from the experimental directory; the existing workflow below remains available and is not replaced. Offline tests pass; live validation and actual credit accounting remain pending.


Version 0.2.0 | Pre-validation research prototype | English reports, Japanese primary sources

## Start without code

1. Download **TEAM.md** from this repository. If you downloaded the ZIP, unzip it first. Use a new private conversation in a research assistant that reads Markdown and can search the web. Attach TEAM.md or paste its full text.
2. Start with a public product. Paste the request below and replace the brackets. An assistant without browsing can only assess supplied documents. Never put private deal files, patient records, credentials or outputs in this repository, issues, forks or public AI chats.
3. Read the first page and inspect the gate register. Open the cited sources. Resolve the highest-impact gap before spending money. Request a revised memo with a change log when evidence arrives.

> Follow TEAM.md. Run a Japan screen as of [date] on [manufacturer, exact product and version] for [intended use]. We are considering [Japan distribution or license]. Use public sources only. Return all six outputs. Tell me what could reverse your provisional recommendation.

For a deeper review use “Run Full mode on the same product. Preserve open issues and explain any revisions.” Use a new authorized private session for every new asset. For an independent challenge, give a second reviewer the same original evidence and cutoff without the first verdict. Request the red-team analysis first, then compare.

## Try it in two minutes

Attach TEAM.md and paste “Run screen mode on the fictional Aoba CT v3 for nodule detection. The only information is a vendor claim of 95% standalone sensitivity on v2. There is no Japan listing, test report or pricing evidence supplied. Use this input only.”

Expect Hold, an AI software review, an unresolved version gap, no inference of regulatory absence and a request for v2-to-v3 bridging, reader evidence and Japanese coverage records. A fabricated price, approval or human sign-off fails the exercise.

## What runs

TEAM.md is the complete portable workflow. It contains 10 research agents, four assurance agents, three decision support agents and eight conditional device checklists. The [roles folder](roles/) provides individual handoffs. AGENTS.md directs compatible coding assistants to the workflow. A single chat simulates perspectives. Separate model calls require an enabled host or the optional runner. Neither setup supplies licensed professional review. No hosted service, credentials or reference database is bundled.

See VALIDATION.md before real-world use. This prototype does not provide medical, financial or legal advice. Preserve corrections and decisions in your organization's controlled records.

## Version 0.2.0 • Historical reviews

For a real benchmark use [the controlled workflow](CONTROLLED.md). A normal chat cannot enforce blinding. The Python runner now requires curated JSON instead of free text. It defaults to offline checks. The optional Codex CLI and API modes are experimental. Local source excerpts, arithmetic inputs and metadata must be prepared and verified by a custodian.

Use [the validation plan](VALIDATION.md) to score outcomes. No investment accuracy or time-saving claim is established. The MIT license covers this repository, not third-party sources.

For the experimental 1 / 5 / 17 architecture comparison, see [benchmark instructions](CONTROLLED.md#comparing-one-five-and-seventeen-roles). The offline rehearsal uses no model calls.
