# Live validation — tester's guide

**Purpose:** test the three-core-role, risk-scalable DD pilot on one real asset using a controlled evidence packet. This is independent research evaluation, not an investment recommendation or a production diligence service. The pilot passed offline software tests; successful live dispatch, real-case quality and credit efficiency are not yet established.

## 1. Choose the right repository and version

| Asset | Open this repository branch |
|---|---|
| Medical device for Japan | [Japan MedTech DD — pilot/dynamic-dd](https://github.com/CTu2024/j-medtech-dd/tree/pilot/dynamic-dd) |
| Pharmaceutical licensing / investment | [Pharma DD — pilot/dynamic-dd](https://github.com/CTu2024/pharma-license-in-dd-agent/tree/pilot/dynamic-dd) |

On GitHub, check the branch selector says **pilot/dynamic-dd**, not main. Choose **Code → Download ZIP** and unzip it on your computer (or clone that branch using GitHub Desktop). Open the folder called **experimental/dynamic-dd** inside the downloaded repository. You do not need to be a contributor or have the GitHub plugin to download a public repository. If access is denied, ask the repository owner for access. Do not request access to a private data room.

Record the Git commit shown on the branch when you download it. Leave the original files unchanged. The parent repository workflows are still available; for Pharma, public scouting and authorized primary diligence are separate engagements. Do not transition from scouting to primary diligence automatically.

## 2. Prepare one case before running AI

Use a new public-evidence case, preferably one you know well enough to check independently. Start with a bounded question that would inform the next diligence step, not an entire data room. A historical asset is fine: freeze an assessment date and exclude any evidence released after it.

Keep a separate local folder outside the repository for the case. Prepare these three inputs with an assistant if needed (you do not need to write code):
- **assignment.md:** the exact product and version or formulation, intended use or indication, development stage if known, territory, cutoff date, decision question, and constraints. For devices, specify Japan and the exact product/model. For drugs, specify formulation, route, indication, modality and development status.
- **packet.md:** the actual relevant public-source excerpts, labeled S01, S02, etc., with title, date, URL, page/table/section, and the relevant text or values. Include conflicting evidence and limitations. A URL or sponsor claim alone is not verified evidence. Gather and check sources before execution; the controller does not browse independently. Retain source documents privately where permitted.
- **scope.json:** copy the provided template at `templates/scope.example.json`. Enter the case ID, cutoff, decision, source permission and each product/version × indication × territory, stage and modality. Unknown is acceptable if explicitly marked. Set `scope_confirmed` to true only after personally checking accuracy and authorization.

**Keep the answer key separate.** Before the run, a qualified reviewer writes expected critical risks, key calculations, relevant product/version, stage and regulatory or payment interpretations. Include an objective reference for each. The reviewer should not see the AI report until this reference is frozen. Never give the reference, a prior memo, or information after the cutoff to the agents.

Begin with public-only evidence. Do not upload patient records, contract terms, nonpublic clinical data, internal pricing, credentials or other confidential material. A human must authorize any nonpublic source and the organization's model/data-handling environment separately. The runner may send the complete authorized packet to a model and writes raw prompts and responses to disk.

## 3. Choose how to validate

**Recommended: actual controller execution using a compatible local Codex runtime.** Use the same repository files, selected model identifiers and recorded settings; the controller makes separate model calls. You need Python 3 and a locally authenticated Codex executable supporting the models, flags and JSON usage events specified in the runner. A ChatGPT subscription alone does not prove compatibility. A general web chat cannot be assumed to run the local controller. No coding knowledge is required if a coding assistant can carry out the setup; it must report a blocker rather than bypass controls.

Open the extracted `experimental/dynamic-dd` folder in a coding assistant with local file and terminal access (for example, a compatible Codex environment). Paste this request:

> I am a volunteer testing this DD repository. Read LIVE_VALIDATION.md, README.md, AGENTS.md, docs/shared-controls.md and docs/dynamic-routing.md. Inspect runner.py and config/model-policy.json. Help me prepare assignment.md, packet.md and scope.json in a separate private local folder. Do not see or request my frozen reference answers. Do not edit the controller or install software without permission. Run the offline unit tests and then the dry run (no --execute). Report my runtime, exact executable path, requested model IDs, settings and whether compatible. Before any model call, ask my approval for one small synthetic CLI smoke test. Use the same invocation path and flags as runner.py, check that it returns a single completed-turn usage event with input, cached input and output tokens, record the result, and stop if it fails. If it passes, show me the proposed per-case limits, the dated rate-card estimate, source scope and privacy settings. Wait for my explicit approval for one real-case run. Do not substitute models, retry failures, disable safeguards, increase budget or launch a fallback silently. Run with --execute and the confirmed scope, keep evidence and all outputs outside the repo, and show me the status, memo, verification, routing log and usage summary. Help me complete VALIDATION_FEEDBACK.md without disclosing confidential data.

For an experienced tester, the controller entry points from the experimental folder are:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 runner.py --packet "/path/to/packet.md" --assignment "/path/to/assignment.md" --scope "/path/to/scope.json" --out "/path/to/new-dry-run"
# Only after the separate approved synthetic runtime/usage smoke test passes,
# and the owner approves case scope and limits:
python3 runner.py --packet "/path/to/packet.md" --assignment "/path/to/assignment.md" --scope "/path/to/scope.json" --codex "/path/to/verified/codex" --out "/path/to/new-live-run" --execute
```

Replace all paths. The output folder must not already exist. The default executable path in the runner is Mac-specific; do not assume it exists or point to an older executable accidentally. Do not change your security settings to force a run.

**Fallback: manual analytical usability check in a private AI chat.** If the runtime is unsupported, you can still assess the instructions. Ask the assistant to use the repository files (including the hidden skill folders), and conduct a separate evidence-only Red Team and Evidence Verifier analysis in two fresh sessions before sharing their findings with a fresh Lead session. Give all sessions the identical approved packet and assignment, but no reference answers. Ask the verifier to audit the final draft and material deferrals independently. If you can only use one chat, label it simulated role review. Record manual specialist decisions and exchanges. This is not a controller live test, token-budget enforcement test, or evidence of execution independence beyond the observed separate sessions. Report it as manual review, not a passed full live validation.

## 4. Control resource use

The pilot configuration is provisional: Sol medium reasoning for the core roles, optional Sol or justified Astra high specialists; Standard speed requested. A normal case uses four core calls, up to six if correction is needed; additional specialists are conditional. Default limit: 12 total calls, maximum six optional specialist calls, and 30 estimated rate-card credit equivalents. The controller reserves remaining core review capacity. A single provider call may overrun the soft estimated ceiling; this is not a hard billing cap. Rates in the config are dated, not guaranteed current. Verify effective model, speed, effort, usage availability and spending implications before approval. Stop on missing usage, unsupported runtime, failed verification, unresolved critical risk or insufficient approved budget. No automatic retry or top-up.

Record the smoke-test cost separately. Preserve input/cached input/output token counts, model and reasoning settings, wall time, calls and separately reported actual account consumption if attributable to this run. Do not treat estimated credits as actual billed credits. If actual usage cannot be measured, label unknown. Do not infer savings from fewer agents, from an account quota percentage, or from inconsistent models, evidence scope or settings.

## 5. Review the output as a human

Open the output folder. `summary.json` reports run status, call count and estimated usage, `routing-log.json` records specialist activation/deferral, `memo-for-human-review.md` and `verification.md` are available after a completed audit. A blocked case may only have partial outputs or `preliminary-do-not-rely.md`. Retain raw logs privately. REVIEW_REQUIRED means review is still mandatory; HOLD is not automatically a failure if evidence or budget genuinely prevents a defensible conclusion.

Use the frozen independent reference to evaluate the actual claims (not writing style):
- Every predefined critical risk surfaced or explicitly gated.
- No materially unsupported factual assertion; evidence locators accessible.
- Financial and other material calculations reproduce.
- Regulatory and reimbursement/market-access interpretations correctly scoped.
- Clinical evidence applicable to the precise version, formulation, indication and stage.
- Independent review found or explicitly checked material omissions; disagreement preserved and resolved or escalated.
- Human escalation criteria and evidence cutoff respected.

Rate each Pass / Fail / Not assessable with a specific example. A critical miss or unsupported material assertion is a failed quality gate; missing evidence is not proof of absence. Do not claim a quality pass if the independent reference or final audit was unavailable. Evaluate useful specialist activation, unnecessary activation, and deferred material work separately. Compare against an existing human or AI report only if case scope, cutoff, evidence and evaluation criteria match. Differences in model/settings and architecture must be reported; no credit-savings conclusion without matched measurements.

## 6. Send sanitized feedback

Copy [VALIDATION_FEEDBACK.md](VALIDATION_FEEDBACK.md), fill it in and return it **privately** to the repository owner (CT). One case per form is enough, including cases that fail or stop. You can report a runtime blocker before running a case. Do not post evidence packets, source excerpts under license, answer keys, unpublished investment views, raw logs or credentials in public GitHub issues or pull requests. If needed, share only sanitized technical failure details or a reproducible synthetic example after approval.

Thank you for helping test the architecture. The purpose is to learn where it fails as well as where it works.

## Mandatory regulatory precedent evidence

Before selecting a development or approval pathway, include in the authorized source packet dated primary regulator guidance and review/approval records for the closest applicable precedents, including contradictory examples, and document search scope and cutoff. If no comparable record is found, record the search and uncertainty. For manual web-capable use, do only approved research within the evidence cutoff; the offline controller does not browse. Provide original excerpts to both independent reviewers before the lead. Review the [precedent register](templates/regulatory-precedent.md) alongside the critical-risk gate. Verify that phase sequence/route, evidence package and time/cost are not simply assumed; material unresolved issues must HOLD. Do not include private reference answers or upload confidential case data.
