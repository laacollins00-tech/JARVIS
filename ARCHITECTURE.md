# JARVIS — present architecture

Windows Edge / loopback browser -> local HTTP dashboard -> explicit request
routing and bounded inference -> independent policy and authorized adapters ->
verified results and receipts.

The dashboard candidate has a separate local operator login gate; this is
not real production action authorization. Existing policy, resource and grant
contracts remain independent. Local Ollama is pinned and has no automatic
cloud fallback. SQLite stores local runtime and policy state. Source-controlled
UI is not a trust boundary; server code enforces access.

The expansion layer contains bounded application, browser, device and
perception interfaces. Production drivers, real grants, verified execution and
recovery must be qualified individually. The Test Agent is a separate,
allowlisted diagnostic service with an Issues-only GitHub transport, a durable
replay ledger and supervised local workers. It cannot accept arbitrary code,
commands or remote grants.

See SECURITY.md for trust boundaries and PROJECT_STATUS.md for actual
capability classifications. Preserve original blueprints and historical evidence.
