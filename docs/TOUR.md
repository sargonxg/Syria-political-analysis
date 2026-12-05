# Syria Political Analysis · Verified local tour

This walkthrough contains only commands verified in this environment.
On PEP 668 / externally managed Python hosts, use a virtual environment
before installing extras.

Start with the [policy-case advantage](ADVANTAGE.md): the smoke / policy-case
path is the first recommended inspectable demo.

## 1) Create a virtual environment and install dependencies

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -U pip
.venv/bin/python -m pip install -e '.[dev,desk,test]'
```

## 2) Build and open the complete policy-document case

One-button demo (ensure + print serve command):

```sh
bash scripts/demo_policy_case.sh
```

Preferred manual path (builds `output/policy-case` only when absent):

```sh
.venv/bin/python scripts/ensure_policy_case.py
python3 -m http.server 8768 --bind 127.0.0.1 --directory output/policy-case
```

Fresh temporary directory:

```sh
.venv/bin/python scripts/build_policy_case.py --output /tmp/policy-case
python3 -m http.server 8768 --bind 127.0.0.1 --directory /tmp/policy-case
```

Open `http://127.0.0.1:8768/`.

One-shot smoke check (build + required artifact assertions):

```sh
.venv/bin/python scripts/smoke_policy_case.py --output /tmp/policy-case-smoke
```

## 3) Run the core Python test suite used in CI

```sh
.venv/bin/python -m unittest discover -s tests -v
```

## 4) Run the Node test set used in CI

```sh
node --test cloudflare/worker.test.mjs cloudflare/briefing.test.mjs cloudflare/comparison.test.mjs cloudflare/document-context.test.mjs tests/observations-navigation.test.mjs
```

## Related guides

- [Advantage vs generic dashboards](ADVANTAGE.md)
- [Historical atlas](historical-atlas.md)
- [Policy document knowledge case](policy-document-knowledge.md)
- [Context layers](context-layers.md)
