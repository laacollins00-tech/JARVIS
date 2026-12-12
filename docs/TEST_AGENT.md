# JARVIS Test Agent — extensible local diagnostic executor

**Status:** proposed, operator-installed development infrastructure. No remote
shell, arbitrary command execution, remote code download, tool grants or
automatic changes to JARVIS permissions. Installation and operator acceptance
are required before ChatGPT can request real on-PC tests.

## Architecture

1. ChatGPT (or the trusted repository owner) creates an **issue** in the
   configured GitHub repository. A request has a precise title, bounded JSON
   body, expiration, target ID and one registered test ID.
2. The agent, running under the **current Windows account**, polls GitHub
   Issues every 30 seconds with a fine-grained PAT. It never pulls Git code or
   interprets issue text as Python, PowerShell or shell commands.
3. The agent verifies author, target, schema, expiry, nonce, test ID, empty
   parameters, and persistent JARVIS Stop. It runs one registered plugin at a
   time and refuses overlapping local agents.
4. A durable ledger in ignored .runtime/test-agent prevents automatic reruns.
   If a PC crashes mid-test, the result is UNCERTAIN and the test will **not**
   be replayed. Report upload failure retries only the report post.
5. The agent posts a short, sanitized JSON result as an issue comment. ChatGPT
   can inspect that GitHub issue and evaluate the data. Generated model
   content, raw prompts, private conversations, filesystem contents, secret
   credentials and stack traces are not uploaded.

## Publication boundary

The source repository is public. Diagnostic issue titles, timestamps, target IDs,
nonces, and reports are visible there. Existing configurations default to no
public polling or reporting. Stop old agents manually before updating.

The owner may explicitly authorize public diagnostic metadata publication by
setting `"allow_public_reports": true` in the ignored local
`.runtime/test-agent/config.json`. Setup and issue requests cannot enable this.
Repository identity and visibility are checked before polling and posting.
A later visibility change can expose earlier private reports.

Results require the token account's numeric identity and matching request
identity or exact pending report. Keep the durable ledger and same token
account; changing accounts requires operator review. Every registered plugin
must have an exact publication contract. Invalid historical pending records
require review, not deletion or automatic replay. Registered diagnostics run in a separate supervised Python process with a
restricted environment and no GitHub token. The supervisor terminates the
worker on Stop or deadline and the child watches its parent pipe. If termination
cannot be confirmed, the local Stop marker is set, further tests are blocked,
and the uncertain receipt is retained until operator review. This is not a
general OS sandbox or a guarantee that an external Ollama computation has
stopped. Windows end-to-end qualification is still required.

## Built-in tests

| ID | Action | Typical duration |
| --- | --- | --- |
| environment_health | Read-only Ollama readiness + aggregate Windows memory usage | Seconds |
| model_residency | Three fixed fictional model prompts; record latency/usage, inspect resident model state before and after 8 minutes idle | Around 8–12 minutes |
| memory_breakdown | Read-only grouped Windows process memory: Ollama, Python, Edge, and other apps. No individual names or IDs sent to GitHub | Seconds |

All built-in tests have fixed implementation code. The memory_breakdown result reports aggregate working-set and private-commit estimates by category, not per-process information. Working-set sums double-count shared pages and are not equal to physical RAM consumption. The Python group may include unrelated Python programs.

model_residency uses the *installed*
streaming model settings (currently 5m on main; a separate proposed PR tests
30m retention) and the existing exact model pin. It checks resident status
**before** the third prompt so that prompt cannot hide premature unloading.
A residency report is a measurement, not proof of acceptable performance.

## One-time setup on your Windows laptop

1. After review/merge, fetch the latest JARVIS source and choose the main
   branch. Close the old dashboard/Windows app, then restart it normally.
2. Create a **fine-grained personal access token** on GitHub scoped to
   repository laacollins00-tech/JARVIS. Give it **Issues: Read and write**
   and only automatic metadata read. No Contents write, Actions write, or
   administration scopes. Choose an expiration and renew it when needed.
3. Double-click **Install Test Agent Startup.cmd** for a startup-enabled
   installation, or run **Setup Test Agent.ps1** manually for an on-demand
   install. The wizard writes an ignored configuration and encrypts the PAT
   using Windows user-bound DPAPI. It never writes plaintext token to Git.
4. The default agent target is **windows-primary**. Authorized issue author
   defaults to **laacollins00-tech**. If requests from the ChatGPT GitHub
   connection are posted under a different GitHub account/bot, inspect the
   issue's actual author and explicitly add only that trusted login to the
   local configuration. Do not automatically trust arbitrary contributors.
5. Double-click **Start Test Agent.cmd** once to verify startup. If installed
   as a scheduled task, subsequent sign-ins start the same agent as your
   normal user. The PC must be awake, signed in, and connected to GitHub.
   The agent won't receive GitHub requests while offline.
6. To block new requests, double-click **Stop Test Agent.cmd**. For a future
   restart use **Resume Test Agent.cmd** and **Start Test Agent.cmd**.
   Persistent JARVIS Stop also blocks model-generation tests.

Do **not** send a token to ChatGPT. The token stays on your PC, encrypted in
.runtime/test-agent/token.dpapi and exposed only to the local process. Do not
run this as administrator. GitHub Issues permissions permit posting comments
but do not authorize modification of source-code files.

## Request contract

Create an issue titled:

    [JARVIS TEST] environment_health

Give the issue a raw JSON body (no Markdown wrapper), for example:

    {
      "schema": 1,
      "kind": "jarvis_test_request",
      "target": "windows-primary",
      "test_id": "environment_health",
      "nonce": "a8c41b0f27e3426bac9d81e0720f142c",
      "expires_at": "2026-11-06T23:00:00Z",
      "parameters": {}
    }

The nonce must be a new 32–64-character lowercase hexadecimal identifier,
and expires_at must be a future UTC timestamp at most 24 hours from when the
agent processes it. The example timestamp is illustrative: generate a new
expiry for each request. The issue title and test ID must agree. Only
configured GitHub authors are authorized.

After processing, inspect the issue comment beginning with
JARVIS-TEST-AGENT-RESULT-V1. It contains status completed/blocked/failed/
cancelled/rejected/uncertain and measurements, never generated text.

## Adding a new test type later

1. Implement a function taking TestContext in a new, reviewed Python module
   under jarvis/test_agent/. It must return a bounded JSON-safe dictionary.
2. Register it **explicitly** in registry.SPECS with a stable lowercase ID,
   description, maximum runtime and touches_model flag. Do not load a module
   name, script, URL or code from a request.
3. Document data access, side effects, limits, sensitive-data handling and
   the operator approval required. Add mocked tests that do not require live
   hardware or the internet.
4. Use a new branch/PR and run Windows CI, then test on the PC. Only code
   already installed locally can run: no issue can add a new plugin.
5. For future destructive, privileged or device-effect tests, add a
   **separate local approval gate** first. They must not inherit the default
   permissions of these diagnostic-only plugins.

The registry is intentionally static. Extension happens through reviewed
code, not untrusted GitHub issue payloads.

## Operational limits

- GitHub Issues is a control mailbox, **not** an interactive remote desktop.
  Requests run only on a signed-in Windows machine with the agent running.
- One test per polling cycle. No arbitrary script commands, repository writes,
  task execution, file search, cloud model fallback, or auto-updating source.
- Polling supports at most 500 open issues; older backlogs fail closed.
- Errors are sanitized in GitHub comments; detailed local troubleshooting
  stays on the operator's laptop.
- Tests requiring model inference refuse to run when the existing JARVIS
  durable Stop is active or unavailable.
- A crashed running test is marked uncertain rather than silently retried.
- The agent is **not yet installed** by a GitHub PR. Windows setup is a
  separate deliberate operator action.
