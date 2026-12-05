# Golden path · policy case → atlas → Workbench selection

Canonical inspect path for the Middle East / Syria political analysis kit. Advantage: [ADVANTAGE.md](ADVANTAGE.md). Tour: [TOUR.md](TOUR.md).

## A) Policy-case demo (local)

```sh
bash scripts/demo_policy_case.sh
```

This runs `ensure_policy_case` / smoke against fixtures and prepares a local `output/` tree (gitignored). Serve for browser inspection if desired:

```sh
python3 -m http.server 8765 --directory output
```

## B) Research selection → Workbench reader (optional)

Build or reuse a research-selection JSON from the kit, then open it in [tacitus-workbench](https://github.com/sargonxg/tacitus-workbench) Research selection reader. See Workbench docs for the import shape.

## Boundaries

- Historical / provider-qualified fields only; not causal inference.
- Prefer local ensure/demo over Pages hosting for this kit.
- `output/` must stay untracked; demos write locally.
