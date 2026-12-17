# Current engineering decisions

- Preserve local-first operation and separation of inference from authority.
- Keep source public intentionally for review; no private runtime or raw
  diagnostic information in source or public issue reports.
- Stabilization is inserted ahead of the existing application-control milestone.
  Communication enhancements follow application control, not the reverse.
- Use commit-specific qualification, local testing before hosted merge checks,
  and a narrow set of current status/roadmap documents.
- Treat a single-owner dashboard login as defense in depth, not a same-user OS
  sandbox or permission to execute real applications.
- Retain historical evidence via Git and the evidence registry; do not delete
  unqualified foundations without a dependency and scope decision.

- Use `integration/computer-operation` as the single current development
  candidate from the existing integrated fix-gate baseline; preserve earlier
  branches and main. Adopt the computer operation contract and a separate,
  supervised local acceptance entry point. No automatic production activation.
