# AGENTS.md — `_internal/utils/`

Private helpers. They ship inside the wheel but are not part of the public API.

- `http_client.py` is the only module that imports `requests`. It verifies TLS, never retries,
  follows no redirect, ignores `.netrc`, reads numbers as `Decimal` and raises on any answer
  outside 2xx. Its messages name the call and quote B3's answer. It never adds the query, form,
  headers or body that were sent.
- `browser.py` is the only module that imports `playwright`, which is the optional `imercado`
  extra. So nothing the package root imports may import it. It drops the text of a browser error,
  because Playwright quotes what it typed, passwords included.
- `typing/` is the runtime type checker, vendored from BlueprintX. Only `policy.py` differs, in
  three points: no NumPy knob, because this package does not depend on NumPy; `float` accepts `int`;
  and a violation names the argument without quoting its value, which can be a password.
