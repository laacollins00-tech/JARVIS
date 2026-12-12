# Integration and owner-PC acceptance gate

No production deployment or unrestricted application authority is authorized
by this development candidate. Do not change a running owner checkout merely
to obtain a green result. First stop old Test Agents with the local Stop
launcher, retain local runtime/data and confirm that working changes are
committed on their own branch. Use a separate clean candidate checkout.

## One-time local regression

Use Python 3.13, pinned requirements-dev.txt, Node 22 and Playwright 1.56.0
with Chromium installed. These are test dependencies, not cloud providers.
From the clean candidate root:

    python -m pip install -r requirements-dev.txt
    npm install --no-save --no-package-lock playwright@1.56.0
    npx playwright install chromium
    python tools/check_stabilization.py --browser

Use Check Stabilization.cmd if the checkout has its own .venv.
The summary in .runtime/stabilization/last-summary.json records exact commit
and pass/fail state. Detailed output is private. A dirty checkout, missing
dependency, failing phase or changed commit blocks qualification. No live
desktop actions are run by the gate; browser tests use synthetic local data.
The local Git object audit is separate: python tools/audit_repository_exposure.py.
Review indicators privately and rotate any confirmed leaked credential.

## GitHub settings (owner/admin)

Main was verified unprotected and without rulesets. The GitHub integration
available to the development assistant cannot write branch-protection or
Actions billing settings. Enable a main-targeted branch ruleset/protection:
require pull requests, no force pushes or branch deletion, require the
integration qualification check once it has actually run and passed on an
integration PR, and ensure changes cannot silently bypass the gate. Do not
enable a required check that has never been registered, or use a green skipped
job as proof of regression. Configure review requirements consistent with
available independent reviewers. Verify runner allocation and any account
Actions restrictions first. Use hosted workflows only for integration
milestones; do not open draft PRs for routine edits.

## Live Windows acceptance (owner PC)

- Preserve existing control database and STOP markers; no auto-reset or replay.
- Enroll dashboard passphrase locally; never send it in chat, commits or issues.
- Check unauthenticated requests cannot read runtime state or submit effects.
  Check valid sign-in, rejected credentials, restart/expiry, sign-out and
  independent action permissions. Verify Edge projection, text and voice UI.
- With explicit local opt-in to public diagnostic metadata (or a private
  mailbox), qualify Test Agent identity, no-token worker environment, deadline,
  Stop, crash and replay behavior. Do not post real private diagnostics.
- Check Git history indicators and historical public issue exposure.
- Reconcile any owner-only application-control changes with the integration
  candidate. UAC-02 remains a development preview; keep retired Save As denied.
- Independently verify hosted checks and security review. Do not merge or
  activate effects on the strength of mock tests alone.
