# AGENTS.md — `_internal/utils/`

Private helpers. They ship inside the wheel but are not part of the public API.

- `http_client.py` is the only module that imports `requests`. It verifies TLS, never retries,
  reads numbers as `Decimal` and raises on any refused answer. Its messages name the call, never
  the query, form, headers or body that were sent.
- `typing/` is the runtime type checker, vendored from BlueprintX. Only `policy.py` differs:
  it has no NumPy knob, because this package does not depend on NumPy.
