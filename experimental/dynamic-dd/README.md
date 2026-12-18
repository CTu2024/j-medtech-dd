# Japan medical-device dynamic DD — experimental candidate

**New experimental model portability:** [connect Claude, Gemini or compatible hosted/local models](MODEL_PORTABILITY.md). Existing Codex workflow is preserved. Offline tests only; live endpoints are unvalidated.
Use a single scalable architecture, not a fixed headcount. Three core **roles** persist; calls and optional specialists scale with risk. All 17 original role briefs remain in 13 reusable skills; original five/17 variants and prior three-role fixed prototype remain separate fallbacks. Historical validation of a predecessor does not validate this implementation.
- Read AGENTS.md and docs/dynamic-routing.md; use docs/shared-controls.md and the existing clinical/regulatory gates.
- Scope source packet, question, jurisdiction, version, cutoff, owner and permitted evidence. No keys, future outcomes or prior memos in role input.
- For supported CLI, dry run first: `python3 runner.py --packet /private/packet.md --assignment /private/question.md --out /private/dry-run`. Explicit `--execute` enables actual model calls; do not run until minimal local runtime/telemetry test has passed. Optional `--skills` specifies selective Lead domain skills; default screens all concise domain summaries, specialist deep references loaded only for scoped task. Record omitted/deferred domains; never bypass critical screening.
- Output is REVIEW_REQUIRED or HOLD, not approval. Inspect memo, verification, routing-log and summary. Use fresh output directory. Preserve raw logs privately; they contain inputs. Use public evidence or explicitly authorized sources only.
- Tests: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v`. Mocked orchestration and arithmetic are software tests, not live due diligence.
- No global installation, no automatic spending, no fallback supersession. Live CLI skill activation, dynamic runtime, generalization and cost remain unvalidated.

Live execution also requires a human-confirmed scope file: copy templates/scope.example.json, fill each product/version × indication × territory, cutoff, decision, modality/claimed stage and actual source permission; confirm it only after human review. Pass `--scope /private/scope.json` to the controller. Unknown stage is allowed but is not proof of phase. Optional source_windows in scope map exact packet locator labels to vetted Python character offsets [start, end); with a complete index for a specialist request, only those excerpts plus scope are provided. If incomplete, the full authorized packet is provided and the routing log records that fact. Do not supply a misleading excerpt or unauthorized data. The case owner must validate cutoff and permissions; the controller cannot authenticate these.

## Volunteer testing

Start with the [live validation guide](LIVE_VALIDATION.md) and return the [feedback form](VALIDATION_FEEDBACK.md) privately to the repository owner.

## Release status

Experimental supervised pilot, not production-ready. Offline controller tests only; live dynamic dispatch, telemetry and real-asset quality remain unvalidated. Actual subscription credit savings are not established. Model access varies by runtime and the listed rate card is a dated estimate, not a universal price. All real source packets, outputs and usage logs must stay outside the repository. Existing workflows remain available.
