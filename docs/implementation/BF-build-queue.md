# Strict six-item build queue

Evidence architecture note, 2026-10-03: generated qualification JSON is canonical in `evidence/`; human implementation notes and logs are canonical in `docs/implementation/`. The verified global repair does not add, remove, or reorder any BF item. See `docs/implementation/GLOBAL-evidence-architecture.md` and `evidence/GLOBAL_EVIDENCE_AUDIT.json`.

Authorized by the user on 2026-10-01. This replaces all prior BF execution orders. Complete each item before starting the next. No inferred items, additional feature tracks, creative extras, hardware work, or general backlog expansion. Routine implementation and necessary verification within the current item are authorized.

## 1. Repair planning records

Status: complete

Restore retained history with provenance; reconcile current status and preserve removal decisions.

## 2. Connect chat to existing tools

Status: complete â€” docs/implementation/chat-tools.md, docs/implementation/chat-tools-tests.txt, evidence/chat-tools-live.json

Connect conversation to existing supported file, research and scheduling operations. Preserve current confirmation, cancellation, permissions and verified outcomes; add no new tool category.

## 3. Improve and measure local-model reliability

Status: complete — docs/implementation/local-reliability-acceptance.md (residual model failures documented)

Measure representative failures in existing supported tasks, implement relevant improvements and rerun the same evaluation with regression evidence. Keep processing free; report residual failures honestly.

## 4. Establish useful persistent memory

Status: complete - docs/implementation/personal-memory.md

Implement explicit, inspectable personal/project memory and useful conversation retrieval across restart, with correction and deletion respected. Do not infer or collect new personal information.

## 5. Finish recovery

Status: active

Restore the supported persistent memory/chat and retained project content in an isolated recovery rehearsal without reviving revoked access or replaying effects. Establish the necessary backup destination with the user if unavailable. No unrelated updater or availability expansion.

## 6. Add one practical productivity integration

Status: not started

Implement exactly one user-selected practical productivity integration and verify its intended workflow. Service choice is unresolved; ask when this item becomes active. Do not choose a service or send communications by inference.

## Completion and stop rule

Update this queue and project_status.json with actual evidence. Do not declare broad completion from a mock or documentation alone. If the current item is blocked on required user input, ask once, pause the automation, and do not skip ahead. After item 6 is verified complete, pause automation continue-jarvis-bf-build immediately, verify PAUSED, report final scope, and perform no further development. Only a new explicit user request can expand or restart this plan.

## Preserved decisions

SVG card design, SVG animation, branching stories and SVG recovery remain removed. Persistent local access remains; do not reintroduce expiry or routine approval requests. Keep use free. No subagents. No purchases, publication, messages, ambient capture or device actuation without explicit applicable authorization.

## Evidence and continuity

Item 1: docs/implementation/planning-history-recovered.md preserves both prior records from the pre-feature archive, explicitly as superseded history. evidence/planning-repair.json records provenance and verification. Current retained capability state and 304 passing tests remain in project_status.json. Later retained research-review and source-verification evidence remains in docs/implementation/BF-research-review.md and docs/implementation/BF-source-verification.md.
