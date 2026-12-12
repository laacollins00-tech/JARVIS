# JARVIS security boundaries

Development preview; not approved for production autonomous execution.
Source is public. Keep credentials, runtime files, personal data and
unsanitized diagnostics outside Git. Report security concerns privately.

Loopback and CSRF alone are not operator authentication. Dashboard runtime
routes require a locally enrolled passphrase and an expiring, revocable browser
session. The browser uses a per-origin sessionStorage bearer, never a cookie
shared across loopback ports or credentials in URLs. It is not a defense
against same-origin script injection or same-user OS compromise.
The OS account and local files remain the underlying trust boundary.
Same-user malware, a stolen browser session, or a compromised OS is not isolated.
Static UI and minimal liveness are public on loopback; runtime state is not.
Model output is never
execution authority. Public Test Agent reporting is disabled by default;
authenticated result identity, exact report schemas and the durable ledger
protect diagnostic execution. These changes require local qualification.

Outstanding gates: full content/history exposure review, branch protection,
CI qualification, dashboard authentication acceptance, durable production grants,
Windows qualification of supervised worker deadlines and live acceptance. Do not expand authority
until the relevant gates pass.
