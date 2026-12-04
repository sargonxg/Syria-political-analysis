# Syria Political Analysis · Verified local tour

This walkthrough contains only commands verified in this environment.

## 1) Install dependencies

```sh
python3 -m pip install -e '.[dev,desk,test]'
```

## 2) Build and open the complete policy-document case

```sh
python3 scripts/build_policy_case.py --output /tmp/policy-case
python3 -m http.server 8768 --bind 127.0.0.1 --directory /tmp/policy-case
```

Open `http://127.0.0.1:8768/`.

## 3) Run the core Python test suite used in CI

```sh
python3 -m unittest discover -s tests -v
```

## 4) Run the Node test set used in CI

```sh
node --test cloudflare/worker.test.mjs cloudflare/briefing.test.mjs cloudflare/comparison.test.mjs cloudflare/document-context.test.mjs tests/observations-navigation.test.mjs
```

## Related guides

- [Historical atlas](historical-atlas.md)
- [Policy document knowledge case](policy-document-knowledge.md)
- [Context layers](context-layers.md)
