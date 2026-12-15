# Example: coding agent in CI

Your AI wrote this PR. Verdict proves it's safe and records what it cost.

```yaml
# .github/workflows/verdict.yml
name: Verdict
on: [pull_request]
jobs:
  verdict:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install verdict-proof
      - name: Emit verdict bundle
        run: |
          verdict run --task "${{ github.event.pull_request.title }}" \
            --check "pytest -q" \
            --check "ruff check ." \
            --out verdict.json
      - uses: actions/upload-artifact@v4
        if: always()
        with: { name: verdict-bundle, path: verdict.json }
```

BLOCK fails the job — the PR cannot merge on a silent failure.
