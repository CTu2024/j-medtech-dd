# Model-independent due diligence — Phase 11 experimental pilot

The same three core roles, specialist skills, evidence gates and risk-based routing run through a provider-neutral adapter. The existing Codex runner and `pilot/dynamic-dd` branch remain unchanged. This new branch is for supervised public-evidence evaluation, not production DD or transaction approval.

## Choose a connection

| Connection | Provider examples | Profile protocol |
|---|---|---|
| Hosted Chat Completions API | OpenAI, DeepSeek or other compatible hosted service | openai-compatible |
| Local OpenAI-compatible server | Ollama or another compatible server hosting Llama, Qwen, Mistral or other open-weight models | openai-compatible |
| Anthropic Messages API | Claude | anthropic |
| Google's Gemini Developer API | Gemini | gemini |
| Existing authenticated Codex | Models supported by original runner | use runner.py and LIVE_VALIDATION.md |
| Ordinary web chat / Claude Code / Gemini CLI | Manual separate-role review, or use coding assistant to set up the API runner | manual, not automated provider execution |

Compatibility depends on the exact endpoint, model, version, usage fields and output behavior. Not all implementations of a nominally compatible endpoint provide the required fields. Claude Code and Gemini CLI are **not** new native CLI adapters in this release; they can help configure the API runner. API accounts and charges may be separate from chat subscriptions. No live endpoint or named model has been qualified in this implementation.

## No-code setup with a coding assistant

1. Download the `pilot/model-portability` branch of the appropriate repository, unzip it and open `experimental/dynamic-dd` with a coding assistant that has local terminal access. Use Python 3.9 or later. No extra Python packages needed.
2. Choose a model and endpoint using official provider instructions. A local open-weight model must already be installed and served by a compatible endpoint. Do not allow installations, downloads, endpoint permission changes or remote calls without your approval. Localhost does not guarantee local inference: verify the server actually uses local weights and does not proxy remotely.
3. Copy `config/portable.example.json` outside the repository. Replace exact model identifiers, choose protocol, approve the exact endpoint and configure limits. Set the expected **response model identifier** explicitly (it may differ from the request ID). Use a provider key in an environment variable only. Do not paste API keys into chat, configs, GitHub or feedback. An existing working provider credential/account is required for remote endpoints.
4. Use one model initially across the three roles or explicitly map separate profiles to them. Keep the status `evaluation-only`; qualification level denotes the target task, not achieved performance. Review the total tokens and reserve for all six possible core calls. Model/provider default settings are used unless supported by a future verified adapter; no uniform reasoning effort or speed is claimed.
5. Run offline tests and a no-network dry run. Approve one small synthetic smoke test per distinct mapped profile. A real case may start only after all profiles pass and the owner confirms source scope and budget. Smoke receipts bind to the exact configuration hash; they are locally generated records, not cryptographic provider attestations or proof of scientific competence.
6. Prepare the three case files and independent frozen reference in [LIVE_VALIDATION.md](LIVE_VALIDATION.md). **Public-only evidence** for this pilot, even on local servers. Keep config, input evidence, output, logs and feedback outside the Git repository.
7. Approve one live attempt. Stop if unavailable, usage is missing, output is incomplete, the model identity mismatches, final verification fails, or a material issue is unresolved. Do not automatically retry, substitute a model, or expand the budget.
8. Complete [VALIDATION_FEEDBACK.md](VALIDATION_FEEDBACK.md) privately, identifying the portable API runtime, exact model(s), token budget and actual billing (if attributable), qualification status and comparator. Failures are useful.

Paste this into a local coding assistant:

> Read MODEL_PORTABILITY.md, LIVE_VALIDATION.md, portable_runner.py and config/portable.example.json. Help me use one model that I already have access to. Do not install software, pull weights, request credentials for chat, or send anything to an endpoint without permission. Explain the exact endpoint and model I must configure. Store only environment variable names, never keys, in a private configuration. Set all profiles to evaluation-only; do not assume task qualification. Run offline tests and dry run only. Then ask me to approve the synthetic smoke test for the selected profiles. If successful, help me prepare a public-only real-case evidence packet and scope, excluding reference answers and post-cutoff material. Show me limits and billing uncertainty; wait for my separate approval. Run once, show the usage records, memo, verification and routing log; help me submit sanitized validation feedback. Preserve original controller and skills, do not change remote Git branches.

## Protocol profiles

Use the sample profile as a starting point (its placeholder model IDs deliberately fail until filled). Exact model IDs are chosen by the tester, not hard-coded.

| Protocol | Base URL example | API secret environment variable | Output limit field |
|---|---|---|---|
| OpenAI-compatible hosted | https://api.openai.com/v1 or another explicitly trusted compatible base | e.g. OPENAI_API_KEY or provider-specific variable | max_completion_tokens or max_tokens per endpoint |
| OpenAI-compatible loopback | http://127.0.0.1:11434/v1 | empty for a local unauthenticated server | max_tokens if supported |
| Anthropic Messages | https://api.anthropic.com/v1 | e.g. ANTHROPIC_API_KEY | native |
| Gemini Developer API | https://generativelanguage.googleapis.com/v1beta | e.g. GEMINI_API_KEY | native |

Use official references: [OpenAI Chat API](https://platform.openai.com/docs/api-reference/chat), [Anthropic Messages](https://platform.claude.com/docs/en/api/messages), [Gemini GenerateContent](https://ai.google.dev/api/generate-content), [Ollama OpenAI compatibility](https://docs.ollama.com/api/openai-compatibility). HTTPS required for remote endpoints; only loopback permits HTTP. Remote endpoints require explicit approval. The native adapters restrict hosts; redirects and environment proxies are disabled. Compatible proxy/gateway behavior still needs verification. No tools are offered to providers. Prompts explicitly treat source material as untrusted. API calls are independent stateless requests, not a guarantee of physical isolation or different model weights.

Experienced testers may run these commands from the pilot folder. Replace all paths with real private paths.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 portable_runner.py --config /private/profile.json --out /private/new-dry-run
# Separate human approval: one synthetic probe per distinct mapped profile.
python3 portable_runner.py --config /private/profile.json --out /private/new-smoke --smoke --approve
# Separate real-case approval; use the same config as the smoke test.
python3 portable_runner.py --config /private/profile.json --packet /private/packet.md --assignment /private/assignment.md --scope /private/scope.json --smoke-receipt /private/new-smoke/smoke-receipt.json --out /private/new-case --execute --approve
```

All output folders must be new and outside the repository. No model calls on dry run. No automatic credential installation. File access and actual provider retention policy remain the owner's responsibility.

## Budgets and measurements

The portable controller reserves future core turns before specialist dispatch. The example defaults (not optimized): 12 maximum total turns, six optional turns, 240,000 total reported token units, 30,000 reservation per profile call, 4,096 requested output tokens, 150,000 maximum prompt bytes, 150-second timeout. The core correction cycle remains limited to one. The sample is not a recommended provider spending limit. Actual tokens may exceed estimates or cap during a call. A byte limit is not a token limit, and provider adherence to output limit must be tested. The smoke test is separate from case budget; one probe/profile, no automatic retries.

Counts include provider-reported input and output, including reasoning where reported separately. Cached inputs count toward the token budget; totals from different tokenizers are not equal-cost units. Missing cache breakdown is marked unknown; malformed or missing total usage stops execution. Evidence requests use historic keys `sol` and `astra` only as route labels for configured standard and escalation profiles, not forced GPT selections.

Optional profile field `usd_rate_card`: object with `input`, `cache_read`, `cache_write`, `output` (USD per million tokens), `as_of` (YYYY-MM-DD) and `source` (verified rate reference). This provides an estimate, not actual charges. If rates or material cache split are unavailable the estimate is unknown (partial totals labeled); never sum different currencies or treat local inference as free. Account subscription consumption, power, GPU, storage, gateway surcharges and other charges are not measured. No dollar hard cap is implemented. Configure provider-side spend limits separately if available; do not change account settings without approval. Keep raw usage and receipts local. Compare costs only with like-for-like scopes, evidence and settings.

## Model qualification (proposed, not certified)

| Level | Target tasks | Qualification evidence |
|---|---|---|
| 1 | Administration / classification | Exact-label test set, no fabricated values, correct scope |
| 2 | Extraction | Source locator accuracy, field/value/unit fidelity, missing-data handling |
| 3 | Specialist analysis | Domain-specific blinded questions, evidence matching, reproducible calculations and material omissions |
| 4 | Core Lead, Verifier, Red Team | Frozen real/historical cases, all critical gates pass, independent challenge and completeness, accountable domain reviewer |

Before raising a qualification status, define pass/fail criteria and representative cases, test the specific model/version/runtime/settings, freeze the reference before inference, and preserve reviewer evidence and known limitations. A profile status of qualified is a human declaration with a reference, not an automatically verified certificate. The portable pilot always remains evaluation-only and public-evidence-only. No L1/L2 dispatch automation exists in this runner; it targets core (L4) and specialist (L3) evaluation. Record cost, runtime, model identity, evidence cutoff and failures. Do not transfer results to new model versions without review.

## What is validated

Offline fixture tests cover protocol request/response normalization, safety checks, configuration, mock smoke receipts, controller flow, usage and budget reservations. They do not establish real API access, actual price, model quality, local model hardware requirements or cross-model equivalence. The next step is one approved synthetic smoke test in each available real environment, then one bounded case with an independent reference. No claim of credit savings or provider qualification is warranted yet.

## Regulatory precedent gate (all providers and manual chats)

Before estimating clinical phases, approval route, schedule or development cost, follow the mandatory Product-specific regulatory precedent gate in docs/shared-controls.md. The same gate is included in every core role prompt through the controller. For packet-only providers, supply authorized, current-at-cutoff official precedent excerpts before execution; no tool browsing is implied. Manual reviewers must receive the same rule and source packet. Use templates/regulatory-precedent.md, independently audit applicability and challenge both generic over-conservatism and unsupported shortcuts. HOLD material pathway-dependent conclusions when the source or bridge is not verified.
