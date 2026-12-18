# Live validation feedback — one case per form

Return privately to CT. Do not include patient data, confidential source excerpts, business terms, private logs, credentials or unpublished investment decisions. Use sanitized references or a public source locator where permitted. Record unknown or not assessable rather than guessing.

## Case and run

| Field | Your entry |
|---|---|
| Tester / review role (optional alias) | |
| Repository, branch and commit | |
| Run date | |
| Public case / anonymized ID | |
| Domain and exact version/formulation, indication, stage, territory | |
| Assessment cutoff and next-step question (sanitized) | |
| Source packet frozen before run? (yes/no) | |
| Independent reference frozen before run? (yes/no) | |
| Source permission (public-only / authorized) | |
| Test type (controller live / manual independent / one-chat simulation / offline or setup only) | |
| Runtime, OS and Codex version; smoke test result | |
| Model(s), effort, speed requested and confirmed, if known | |
| Final status (REVIEW_REQUIRED / HOLD / blocker / manual result) | |

## Quality gates (independent reviewer)

Mark Pass / Fail / Not assessable, with a sanitized evidence example. Do not mark Pass simply because the AI gave itself a PASS.

| Gate | Result | Example / explanation |
|---|---|---|
| All predefined critical risks surfaced or explicitly gated | | |
| Material claims supported by applicable source evidence | | |
| Material financial and quantitative calculations reproducible, or not applicable | | |
| Regulatory and reimbursement / market-access conclusions correct for scope | | |
| Clinical evidence matched relevant version, formulation, indication and stage | | |
| Independent reviewers checked omissions; material dissent handled or escalated | | |
| Human escalation and historical evidence cutoff respected | | |

**Critical risks missed or unsupported claims (sanitized):**
**Material issues the system correctly held/escalated:**
**Independent reviewer assessment of final memo:**
**Overall quality gate (pass / fail / not established; why):**

## Specialist activation and resource usage

| Field | Your entry |
|---|---|
| Configured limits: all calls / specialist calls / estimated credits | |
| Total calls / core calls / optional specialist calls | |
| Which specialists activated and why? | |
| Unnecessary activations? Missed necessary specialists? | |
| Material deferrals and reason | |
| Elapsed time (exclude setup; state units) | |
| Input tokens / cached input / output tokens by model, if measured | |
| Estimated credit equivalents and rate-card date | |
| Actual attributable account credits, if measured; otherwise unknown | |
| Smoke test usage reported separately? | |
| Unexpected error, retry, model substitution or budget overrun? | |

## Comparator, if available

- Human or earlier AI assessment (version/model):
- Same frozen packet, cutoff, decision and judging criteria? (yes/no; differences):
- Same model/effort/speed for architecture comparison? (yes/no; differences):
- Comparable actual usage measurements? (yes/no; methodology):
- Material differences in quality or omissions:
- Any scientifically defensible quality/cost comparison? (explain, or not established):

## Improvements

- Most useful aspects:
- Most serious blocker or mistake:
- Specific recommended change:
- Would you use another supervised pilot? Why?
