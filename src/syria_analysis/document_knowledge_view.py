"""A self-contained, text-safe policy-document study; no external runtime requests."""

from __future__ import annotations

import base64
import hashlib
import html

CSS = """
:root{font-family:system-ui,sans-serif;color:#24342f;background:#fafbf8;font-size:15px;line-height:1.6}*{box-sizing:border-box}body{margin:0}main{max-width:1120px;margin:auto;padding:48px 24px}h1{font-size:clamp(28px,4vw,46px);line-height:1.12;max-width:850px;letter-spacing:-.04em}h2{font-size:23px;margin-top:40px}h3{font-size:17px}a{color:#126153}button,select{font:inherit;max-width:100%;padding:10px;background:white;color:#24342f;border:1px solid #83978b;border-radius:3px}select{width:100%}summary{cursor:pointer;padding:12px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f0f3ed;padding:18px;max-height:380px;overflow:auto}blockquote{border-left:2px solid #66978b;margin:12px 0;padding:8px 18px}small,.meta{color:#51655a}.meta{font-size:13px}.grid{display:grid;grid-template-columns:1.2fr 1fr;gap:32px}.row{border-top:1px solid #d3dcd3;padding:16px 0}.stats{display:flex;flex-wrap:wrap;gap:16px;margin:20px 0}.stats span{border:1px solid #d3dcd3;padding:10px 16px}.stats strong{display:block;font-size:22px}.label{font-size:12px;letter-spacing:.08em;text-transform:uppercase}.graph{width:100%;height:auto;border:1px solid #d3dcd3;background:white}svg text{font-size:13px;fill:#24342f}svg line{stroke:#a7bdb2;stroke-width:1.3}svg circle{fill:#e6efea;stroke:#456d5e}svg a:focus circle{stroke:#bf452e;stroke-width:3}article:target{outline:2px solid #bf452e;outline-offset:5px}code{overflow-wrap:anywhere}nav{display:flex;gap:22px;flex-wrap:wrap;margin:18px 0}[hidden]{display:none!important}.note{background:#edf2ec;padding:15px}.empty{background:#f7f1ea;border:1px solid #d9c4a8;padding:16px;margin:16px 0}table{border-collapse:collapse;width:100%}th,td{padding:10px;text-align:left;border-bottom:1px solid #d3dcd3}.scroll{overflow:auto}section{scroll-margin-top:20px}a:focus-visible,summary:focus-visible,select:focus-visible{outline:2px solid #bf452e;outline-offset:4px}@media(max-width:700px){.grid{grid-template-columns:1fr}main{padding:28px 18px}.stats{gap:8px}.stats span{flex:1;min-width:130px}h1{font-size:32px}}
"""
JS = """
const selector=document.getElementById('task');
const status=document.getElementById('status');
function choose(){
  if(!selector||!selector.options.length){
    if(status)status.textContent='No research task is available in this case.';
    for(const panel of document.querySelectorAll('[data-task]'))panel.hidden=true;
    return;
  }
  const selected=selector.selectedOptions[0];
  if(!selected){
    if(status)status.textContent='Select a research question to open its evidence panel.';
    for(const panel of document.querySelectorAll('[data-task]'))panel.hidden=true;
    return;
  }
  for(const panel of document.querySelectorAll('[data-task]'))panel.hidden=panel.dataset.task!==selector.value;
  if(status)status.textContent='Showing: '+selected.textContent;
}
if(selector){selector.addEventListener('change',choose);choose();}
else if(status){status.textContent='Task selector is missing from this page.';}
"""

DEFAULT_TRANSFORMATION = (
    "Offsets refer to the supplied document.txt text. "
    "Publisher completeness and source authenticity are not established."
)
DEFAULT_LICENSE = "Source rights not supplied; review redistribution separately."


def _hash(value):
    return base64.b64encode(hashlib.sha256(value.encode()).digest()).decode()


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _receipt_notice(receipt):
    capture = receipt.get("capture")
    if capture is None:
        raw_notice = DEFAULT_TRANSFORMATION
    else:
        _require(
            isinstance(capture, dict),
            "Receipt capture metadata must be an object when supplied",
        )
        raw_notice = capture.get("transformation") or DEFAULT_TRANSFORMATION
        _require(isinstance(raw_notice, str), "Capture transformation must be text")
    license_info = receipt.get("license")
    if license_info is None:
        basis = DEFAULT_LICENSE
    else:
        _require(
            isinstance(license_info, dict),
            "Receipt license metadata must be an object when supplied",
        )
        basis = license_info.get("basis") or DEFAULT_LICENSE
        _require(isinstance(basis, str), "License basis must be text")
    return raw_notice, basis


def _validate_task_selection(task_id, claims, paragraphs, entities):
    _require(isinstance(claims, list), f"Task {task_id} assertions must be a list")
    _require(
        isinstance(paragraphs, dict),
        f"Task {task_id} paragraphs must resolve to an object map",
    )
    claim_ids = []
    for claim in claims:
        _require(
            isinstance(claim, dict) and isinstance(claim.get("id"), str),
            f"Task {task_id} contains an invalid assertion",
        )
        claim_ids.append(claim["id"])
    _require(
        len(claim_ids) == len(set(claim_ids)),
        f"Task {task_id} selection contains duplicate assertions",
    )
    selected = set(claim_ids)
    for claim in claims:
        requires = claim.get("requires", [])
        _require(
            isinstance(requires, list),
            f"Assertion {claim['id']} requires must be a list",
        )
        missing_deps = [
            required for required in requires if required not in selected
        ]
        _require(
            not missing_deps,
            f"Selection for {task_id} dropped required context: {', '.join(missing_deps)}",
        )
        paragraph_ids = claim.get("paragraph_ids")
        _require(
            isinstance(paragraph_ids, list) and paragraph_ids,
            f"Assertion {claim['id']} is missing evidence paragraphs",
        )
        for pid in paragraph_ids:
            _require(
                pid in paragraphs,
                f"Selection for {task_id} is missing evidence paragraph {pid}",
            )
            span = paragraphs[pid].get("span")
            _require(
                isinstance(span, dict)
                and isinstance(span.get("start"), int)
                and isinstance(span.get("end"), int),
                f"Selection for {task_id} has malformed span on paragraph {pid}",
            )
            _require(
                isinstance(paragraphs[pid].get("text"), str),
                f"Selection for {task_id} is missing text on paragraph {pid}",
            )
        for field in ("subject_id", "object_id"):
            _require(
                claim.get(field) in entities,
                f"Selection for {task_id} references unknown entity {claim.get(field)}",
            )
        addressed = claim.get("addressed_to_ids", [])
        _require(
            isinstance(addressed, list),
            f"Assertion {claim['id']} addressed actors must be a list",
        )
        for actor in addressed:
            _require(
                actor in entities,
                f"Selection for {task_id} references unknown addressed actor {actor}",
            )


def viewer(text, receipt, model, selections, evaluations):
    e = lambda value: html.escape(str(value), quote=True)
    _require(isinstance(receipt, dict), "Receipt must be an object")
    _require(
        isinstance(model, dict) and isinstance(model.get("tasks"), list),
        "Model tasks are required",
    )
    _require(isinstance(selections, dict), "Selections must be an object")
    _require(isinstance(evaluations, dict), "Evaluations must be an object")
    entities = {
        row["id"]: row
        for row in model.get("entities", [])
        if isinstance(row, dict) and isinstance(row.get("id"), str)
    }
    panels = []
    for task in model["tasks"]:
        _require(
            isinstance(task, dict) and isinstance(task.get("id"), str), "Invalid task"
        )
        key = task["id"]
        _require(key in selections, f"Missing selection for task {key}")
        _require(key in evaluations, f"Missing evaluation for task {key}")
        selection = selections[key]
        _require(isinstance(selection, dict), f"Selection for {key} must be an object")
        context = selection.get("context")
        _require(isinstance(context, dict), f"Selection context for {key} is required")
        result = evaluations[key]
        _require(isinstance(result, dict), f"Evaluation for {key} must be an object")
        claims = context.get("assertions", [])
        paragraph_rows = context.get("paragraphs", [])
        _require(
            isinstance(paragraph_rows, list), f"Task {key} paragraphs must be a list"
        )
        paragraphs = {
            p["id"]: p
            for p in paragraph_rows
            if isinstance(p, dict) and isinstance(p.get("id"), str)
        }
        _validate_task_selection(key, claims, paragraphs, entities)
        edge_lines, nodes = [], []
        claim_y = {claim["id"]: 56 + 47 * index for index, claim in enumerate(claims)}
        evidence_y = {pid: 56 + 40 * index for index, pid in enumerate(paragraphs)}
        cy = 56 + 47 * (len(claims) - 1) / 2 if claims else 56
        for claim in claims:
            y = claim_y[claim["id"]]
            edge_lines.append(f'<line x1="80" y1="{cy}" x2="260" y2="{y}"/>')
            for pid in claim["paragraph_ids"]:
                edge_lines.append(
                    f'<line x1="260" y1="{y}" x2="535" y2="{evidence_y[pid]}"/>'
                )
            for required in claim.get("requires", []):
                other = claim_y[required]
                edge_lines.append(
                    f'<path d="M250 {y} C205 {y},205 {other},250 {other}" stroke="#ac8150" stroke-dasharray="3 3" fill="none"><title>{e(claim["id"])} requires {e(required)}</title></path>'
                )
            nodes.append(
                f'<a href="#{e(key)}-{e(claim["id"])}" aria-label="Inspect {e(claim["id"])}"><circle cx="260" cy="{y}" r="7"/><text x="270" y="{y + 18}">{e(claim["id"])}</text></a>'
            )
        for pid, y in evidence_y.items():
            nodes.append(
                f'<circle cx="535" cy="{y}" r="5"/><text x="548" y="{y + 5}">{e(pid)}</text>'
            )
        if claims:
            graph_height = 105 + max(len(claims) * 47, max(len(paragraphs), 1) * 40)
            graph = f'<svg class="graph" viewBox="0 0 620 {graph_height}" role="group" aria-labelledby="{key}-graph-title"><title id="{key}-graph-title">Actual source, assertion, evidence and qualification relationships. Select an assertion to inspect it below.</title><text x="25" y="24">Source</text><text x="230" y="24">Draft assertion</text><text x="510" y="24">Passage</text>{"".join(edge_lines)}<circle cx="80" cy="{cy}" r="12"/><text x="20" y="{cy + 35}">Document</text>{"".join(nodes)}</svg>'
            empty_note = ""
        else:
            graph = (
                '<p class="empty" role="status">No assertions were selected for this task. '
                "Rebuild from dependency-closed context before inspecting the graph.</p>"
            )
            empty_note = (
                '<p class="empty" role="status">This task panel has no draft assertions to inspect. '
                "The complete prompt below still lists omissions explicitly.</p>"
            )
        details = []
        for claim in claims:
            subject = entities[claim["subject_id"]]
            target = entities[claim["object_id"]]
            typed = f"{subject['type']} · {subject['label']} → {claim['relation_id']} → {target['type']} · {target['label']}"
            quotes = "".join(
                f"<blockquote><small>{e(pid)} · bytes {p['span']['start']}–{p['span']['end']}</small><p>{e(p['text'])}</p></blockquote>"
                for pid in claim["paragraph_ids"]
                for p in [paragraphs[pid]]
            )
            actor_labels = [entities[a]["label"] for a in claim["addressed_to_ids"]]
            details.append(
                f'<article class="row" id="{e(key)}-{e(claim["id"])}"><span class="label">{e(claim["epistemic_type"])} · unreviewed draft</span><h3>{e(claim["id"])}</h3><p class="meta">{e(typed)}</p><p>{e(claim["statement"])}</p><p><strong>Source verb:</strong> {e(claim["source_verb"])}</p><p><strong>Qualification:</strong> {e(claim["qualifications"])}</p><p><strong>Addressed roles:</strong> {e("; ".join(actor_labels) or "No addressed actor encoded")}</p><p><strong>Required context:</strong> {e(", ".join(claim.get("requires", [])) or "None declared")}</p><details><summary>Exact source passages and local UTF-8 spans</summary>{quotes}</details></article>'
            )
        missing_required = result.get("seed_only_missing_required_ids") or []
        _require(
            isinstance(missing_required, list),
            f"Evaluation for {key} has an invalid missing-required list",
        )
        panels.append(
            f'''<section data-task="{e(key)}"><h2>{e(task["label"])}</h2><p>{e(task["question"])}</p><div class="stats"><span><strong>{len(claims)}</strong>selected assertions</span><span><strong>{len(paragraphs)} / {result.get("total_paragraphs", 0)}</strong>selected text blocks</span><span><strong>{selection.get("prompt_bytes", 0):,}</strong>complete prompt bytes</span></div><div class="grid"><div><h3>Follow the evidence</h3>{graph}<p class="meta">Solid links connect the source, draft assertions and exact passage IDs. Dashed links retain declared required context. The same relationships are listed below; spatial proximity has no analytical meaning.</p></div><div><h3>What does selection preserve?</h3><p>Explicit task seeds bring their declared qualifications. A small seed-only prompt misses: <strong>{e(", ".join(str(x) for x in missing_required) or "none in this task")}</strong>.</p><div class="scroll"><table><caption>Exact UTF-8 prompt measurements</caption><thead><tr><th scope="col">Input</th><th scope="col">Bytes</th></tr></thead><tbody><tr><th scope="row">Original normalized source</th><td>{result.get("source_text_bytes", 0):,}</td></tr><tr><th scope="row">All structured assertions</th><td>{result.get("full_structured_prompt_bytes", 0):,}</td></tr><tr><th scope="row">Selected + dependencies</th><td>{result.get("selected_prompt_bytes", 0):,}</td></tr><tr><th scope="row">Seeds only (negative comparison)</th><td>{result.get("seed_only_prompt_bytes", 0):,}</td></tr></tbody></table></div><p class="meta">The structured prompt is larger than this short original. Compared with the full structured baseline, selection includes fewer records. Bytes are not tokens, cost, speed or evidence of better generated answers.</p><nav aria-label="{e(key)} exports"><a href="contexts/{e(key)}.json" download>Context JSON</a><a href="contexts/{e(key)}.txt" download>Draft prompt</a></nav></div></div>{empty_note}{"".join(details)}<details><summary>Inspect complete prompt, including omissions</summary><pre>{e(selection.get("prompt", ""))}</pre></details></section>'''
        )
    options = "".join(
        f'<option value="{e(t["id"])}">{e(t.get("label", t["id"]))}</option>'
        for t in model["tasks"]
    )
    raw_notice, license_basis = _receipt_notice(receipt)
    publication_link = (
        f'<a href="{e(receipt["uri"])}" target="_blank" rel="noopener noreferrer">Official publication</a>'
        if receipt.get("uri")
        else "<span>No original publication URL supplied</span>"
    )
    published = receipt.get("published_on") or "not supplied"
    signed = receipt.get("signed_on") or "not supplied"
    title = receipt.get("title") or "Untitled policy document"
    assertion_count = len(model.get("assertions") or [])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{_hash(JS)}'; style-src 'sha256-{_hash(CSS)}'; connect-src 'none'; img-src data:; base-uri 'none'; form-action 'none'"><link rel="icon" href="data:,"><title>Policy document → qualified context · TACITUS</title><style>{CSS}</style></head><body><main><p class="label">TACITUS · Local policy-document case</p><h1>One instrument. Its instructions, qualifications and gaps.</h1><p>{e(title)} · signed {e(signed)} · published {e(published)}</p><p class="note">Historical document study. Complete source text is retained; {assertion_count} supplied semantic annotations are unreviewed drafts. This does not establish current legal status, implementation, complete semantic extraction or improved AI answers.</p><nav aria-label="Study navigation"><a href="#case">Explore a question</a><a href="#source">Complete captured text</a><a href="graph.jsonld" download>Qualified JSON-LD graph</a><a href="research.sqlite3" download>Local SQLite database</a></nav><section id="case"><h2>Choose a research task</h2><label for="task">Research question</label><select id="task">{options}</select><p id="status" class="meta" role="status"></p>{"".join(panels) or '<p class="empty" role="status">No research tasks are present in this case model.</p>'}</section><section id="source"><h2>Source and normalization</h2><p>{e(raw_notice)}</p><p>Raw response SHA-256: <code>{e(receipt.get("sha256") or "not supplied")}</code><br>Normalized text SHA-256: <code>{e(receipt.get("normalized_sha256") or "not supplied")}</code></p><p>{e(license_basis)}</p><nav aria-label="Source files"><a href="document.txt">Normalized text</a><a href="receipt.json">Capture receipt</a>{publication_link}</nav><details><summary>Read every normalized text block</summary><pre>{e(text)}</pre></details></section></main><script>{JS}</script></body></html>"""
