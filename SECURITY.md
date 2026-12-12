# JARVIS security boundaries

Development preview; not approved for production autonomous execution.
Source is public. Keep credentials, runtime files, personal data and
unsanitized diagnostics outside Git. Report security concerns privately.

Loopback and CSRF are not operator authentication. Model output is never
execution authority. Public Test Agent reporting is disabled by default;
authenticated result identity, exact report schemas and the durable ledger
protect diagnostic execution. These changes require local qualification.

Outstanding gates: full content/history exposure review, branch protection,
CI qualification, real operator authentication, durable production grants,
Windows qualification of supervised worker deadlines and live acceptance. Do not expand authority
until the relevant gates pass.
