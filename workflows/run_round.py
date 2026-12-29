"""Automated 3-agent adversarial research round for Imeconcstudy (truncation-free v2).

Usage via run_workflow tool:
    ScriptPath: "c:\\Users\\zatam\\Downloads\\Imeconcstudy\\workflows\\run_round.py"
    Args (optional):
        round_number: int (auto-incremented from existing ledger if omitted)
        focus: str (default baseline sweep across all 3 triangulation domains)
        entries_per_domain: int (default 2)
        model: str (default "inherit")
"""

import json
import pathlib
import re

ROOT = pathlib.Path(WORKSPACES[0]) if WORKSPACES else pathlib.Path(r"c:\Users\zatam\Downloads\Imeconcstudy")
PROTOCOL_PATH = ROOT / "protocol.md"
SCHEMA_PATH = ROOT / "schema" / "study_schema.json"
AGENTS_DIR = ROOT / "agents"
DATA_DIR = ROOT / "data"
REPORTS_DIR = ROOT / "reports"

LEDGER_PATH = DATA_DIR / "mechanism_ledger.json"
COUNTER_PATH = DATA_DIR / "counterexample_registry.json"
CASE_LOG_PATH = DATA_DIR / "case_log.md"
SYNTH_LOG_PATH = DATA_DIR / "synthesis_log.md"

DOMAIN_LABELS = {
    "developmental": "Developmental",
    "pharmacological_clinical": "Pharmacological/Clinical",
    "minimal_biological": "Minimal Biological",
}


def resolve_refs(node, defs):
    """Inline local #/$defs/... JSON Schema refs for validator portability."""
    if isinstance(node, dict):
        if "$ref" in node:
            ref = node["$ref"]
            prefix = "#/$defs/"
            if ref.startswith(prefix):
                name = ref[len(prefix):]
                resolved = resolve_refs(defs[name], defs)
                extras = {k: resolve_refs(v, defs) for k, v in node.items() if k != "$ref"}
                if extras and isinstance(resolved, dict):
                    merged = dict(resolved)
                    merged.update(extras)
                    return merged
                return resolved
        return {k: resolve_refs(v, defs) for k, v in node.items()}
    if isinstance(node, list):
        return [resolve_refs(v, defs) for v in node]
    return node


def next_numeric_id(entries, prefix):
    max_num = 0
    pat = re.compile(rf"^{re.escape(prefix)}(\d+)$")
    for e in entries:
        m = pat.match(str(e.get("id", "")))
        if m:
            max_num = max(max_num, int(m.group(1)))
    return max_num + 1


def fmt_score(axis_obj):
    if not isinstance(axis_obj, dict):
        return "N/A /3"
    s = axis_obj.get("score")
    if s is None:
        return "N/A /3"
    return f"{s}/3"


def short_score(axis_obj):
    if not isinstance(axis_obj, dict) or axis_obj.get("score") is None:
        return "-"
    return str(axis_obj.get("score"))


def compact_mechanism_index(entries):
    """1-line-per-entry index preventing prompt truncation in later rounds."""
    if not entries:
        return "(none yet)"
    lines = []
    for e in entries:
        r = e.get("rubric", {})
        scores = ",".join([
            short_score(r.get("recurrence_feedback_density")),
            short_score(r.get("global_integration_bottleneck")),
            short_score(r.get("boundary_maintenance_me")),
            short_score(r.get("transition_signature")),
        ])
        cit = e.get("citation", {})
        auth_first = str(cit.get("authors", "?")).split(",")[0].strip()
        lines.append(
            f"- {e.get('id')} | R{e.get('round')} | {e.get('domain')} | {e.get('level')} "
            f"| [{scores}] | conf={e.get('confidence')} | {e.get('case_name')} "
            f"| {auth_first} ({cit.get('year', '?')}, {cit.get('identifier', 'no-id')})"
        )
    return "\n".join(lines)


def compact_counterexample_index(entries):
    """1-line-per-entry index preventing prompt truncation in later rounds."""
    if not entries:
        return "(none yet)"
    lines = []
    for c in entries:
        cit = c.get("citation", {})
        auth_first = str(cit.get("authors", "?")).split(",")[0].strip()
        targets = ",".join(c.get("target_mechanism_ids", [])) or "cross"
        lines.append(
            f"- {c.get('id')} | R{c.get('round')} | {c.get('threat_level')} | targets={targets} "
            f"| {c.get('counterexample_name')} | {auth_first} ({cit.get('year', '?')}, {cit.get('identifier', 'no-id')})"
        )
    return "\n".join(lines)


def format_case_markdown(entry, triggered_counters):
    domain_label = DOMAIN_LABELS.get(entry.get("domain", ""), entry.get("domain", "Unknown"))
    rubric = entry.get("rubric", {})
    rec = fmt_score(rubric.get("recurrence_feedback_density"))
    glob = fmt_score(rubric.get("global_integration_bottleneck"))
    bnd = fmt_score(rubric.get("boundary_maintenance_me"))
    trn = fmt_score(rubric.get("transition_signature"))

    if triggered_counters:
        ce_text = "; ".join(
            f"{c['id']} ({c['threat_level']}): {c['counterexample_name']}"
            for c in triggered_counters
        )
    else:
        ce_text = "None triggered in this round (audit pending)."

    xrefs = entry.get("cross_reference_ids") or []
    xref_text = ", ".join(xrefs) if xrefs else "None yet"
    cit = entry.get("citation", {})
    cit_str = f"{cit.get('authors', '?')} ({cit.get('year', '?')}), {cit.get('identifier', 'no-id')}"

    return (
        f"### Case: {entry.get('case_name', entry.get('id', 'Unnamed'))} (`{entry.get('id')}` | Round {entry.get('round')} | `{entry.get('level')}`)\n"
        f"* **Domain:** {domain_label}\n"
        f"* **Rubric Scores:** Recurrence: `{rec}` | Global Integration: `{glob}` | Boundary Maintenance: `{bnd}` | Transition Signature: `{trn}`\n"
        f"* **Key Evidence / Metric:** {entry.get('key_evidence_metric', '')} — Citation: {cit_str}\n"
        f"* **What Disappeared / Appeared at the Threshold:** {entry.get('what_disappeared_or_appeared', '')}\n"
        f"* **Counter-Example / Blind Spot Triggered:** {ce_text}\n"
        f"* **Cross-Reference Link:** {xref_text}\n"
    )


def format_round_report(round_num, focus, cart_out, hunt_out, synth_out, counters_by_mid):
    lines = [
        f"# Round {round_num:02d} Report — Consciousness & Emergence of Self Study",
        "",
        f"**Focus:** {focus}",
        f"**New Mechanism Cases:** {len(cart_out.get('entries', []))}",
        f"**New Counter-Examples:** {len(hunt_out.get('counterexamples', []))}",
        "",
        "## 1. Agent 1 — The Cartographer",
        "",
        f"**Emerging Cross-Domain Pattern:** {cart_out.get('emerging_cross_domain_pattern', '')}",
        "",
    ]
    for e in cart_out.get("entries", []):
        lines.append(format_case_markdown(e, counters_by_mid.get(e.get("id"), [])))
    if cart_out.get("gaps_noticed"):
        lines.append("### Gaps Noticed")
        for g in cart_out["gaps_noticed"]:
            lines.append(f"- {g}")
        lines.append("")

    lines.extend([
        "## 2. Agent 2 — The Blind-Spot Hunter",
        "",
        f"**Highest-Risk Claim:** {hunt_out.get('highest_risk_claim', '')}",
        "",
        f"**Premise Audit Notes:** {hunt_out.get('premise_audit_notes', '')}",
        "",
    ])
    for c in hunt_out.get("counterexamples", []):
        cit = c.get("citation", {})
        targets = ", ".join(c.get("target_mechanism_ids", [])) or "cross-domain claim"
        lines.extend([
            f"### {c.get('id')}: {c.get('counterexample_name')} (`{c.get('threat_level')}`)",
            f"- **Targets:** {targets} | **Claim:** {c.get('target_claim', '')}",
            f"- **Citation:** {cit.get('authors', '?')} ({cit.get('year', '?')}), {cit.get('identifier', 'no-id')}",
            f"- **What It Breaks:** {c.get('what_it_breaks', '')}",
            f"- **Recommended Revision:** {c.get('recommended_revision', '')}",
            "",
        ])

    lines.extend([
        "## 3. Agent 3 — The Synthesizer",
        "",
        f"**Surviving Candidate Invariant:** {synth_out.get('surviving_candidate_invariant', '')}",
        "",
        f"**Structural vs. Dynamical Verdict:** {synth_out.get('structural_vs_dynamical_verdict', '')}",
        "",
        f"**4-Axis Decoupling Summary:** {synth_out.get('axis_decoupling_matrix_summary', '')}",
        "",
        f"**Classical Phase Transition / SOC Assessment:** {synth_out.get('classical_phase_transition_assessment', '')}",
        "",
        f"**Non-Classical / Quantum-Information Assessment:** {synth_out.get('nonclassical_quantum_assessment', '')}",
        "",
        f"**Timescale & Decoherence Constraints:** {synth_out.get('timescale_and_decoherence_constraints', '')}",
        "",
        "### Discriminating Empirical Predictions",
        "",
    ])
    for idx, p in enumerate(synth_out.get("discriminating_predictions", []), start=1):
        lines.extend([
            f"{idx}. **{p.get('prediction', '')}**",
            f"   - *Favors classical if:* {p.get('favors_classical_if', '')}",
            f"   - *Favors non-classical if:* {p.get('favors_nonclassical_if', '')}",
            f"   - *Feasible test:* {p.get('feasible_test', '')}",
            "",
        ])
    if synth_out.get("open_blind_spots"):
        lines.append("### Open Blind Spots")
        for b in synth_out["open_blind_spots"]:
            lines.append(f"- {b}")
        lines.append("")
    nrq = synth_out.get("next_round_queries", {})
    lines.append("### Next-Round Queries")
    for q in nrq.get("cartographer_queries", []):
        lines.append(f"- **Cartographer:** {q}")
    for q in nrq.get("blind_spot_hunter_queries", []):
        lines.append(f"- **Blind-Spot Hunter:** {q}")
    lines.append("")
    return "\n".join(lines)


def one_line(text, limit=120):
    s = " ".join(str(text or "").split())
    return s if len(s) <= limit else s[: limit - 3] + "..."


# Load workspace context
protocol_text = PROTOCOL_PATH.read_text(encoding="utf-8")
schema_raw = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
defs = schema_raw["$defs"]
cart_schema = resolve_refs(defs["cartographer_output"], defs)
hunt_schema = resolve_refs(defs["blind_spot_hunter_output"], defs)
synth_schema = resolve_refs(defs["synthesizer_output"], defs)

cart_spec = (AGENTS_DIR / "cartographer.md").read_text(encoding="utf-8")
hunt_spec = (AGENTS_DIR / "blind_spot_hunter.md").read_text(encoding="utf-8")
synth_spec = (AGENTS_DIR / "synthesizer.md").read_text(encoding="utf-8")

ledger = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
counter_reg = json.loads(COUNTER_PATH.read_text(encoding="utf-8"))
synth_log_text = SYNTH_LOG_PATH.read_text(encoding="utf-8")
synth_log_tail = synth_log_text[-4000:] if len(synth_log_text) > 4000 else synth_log_text

cfg = args or {}
existing_rounds = [int(e.get("round", 0)) for e in ledger.get("entries", [])]
round_number = int(cfg.get("round_number") or (max(existing_rounds) + 1 if existing_rounds else 1))
focus = str(
    cfg.get("focus")
    or "Baseline sweep across all 3 triangulation domains (developmental, pharmacological_clinical, minimal_biological) scored on the 4-Axis Multimodal Evaluation Rubric."
)
entries_per_domain = int(cfg.get("entries_per_domain") or 2)
target_domains = cfg.get("target_domains") or ["developmental", "pharmacological_clinical", "minimal_biological"]
target_entries = int(cfg.get("target_entries") or (entries_per_domain * len(target_domains)))
domains_str = ", ".join(f"`{d}`" for d in target_domains)
model_tier = cfg.get("model") or "inherit"

next_m_num = next_numeric_id(ledger.get("entries", []), "M")
next_c_num = next_numeric_id(counter_reg.get("entries", []), "C")

prior_m_index = compact_mechanism_index(ledger.get("entries", []))
prior_c_index = compact_counterexample_index(counter_reg.get("entries", []))
staging_path = DATA_DIR / f"_round_{round_number:02d}_staging.json"

log(f"Starting Round {round_number} (next IDs: M{next_m_num:03d}, C{next_c_num:03d}; model={model_tier}; truncation-free v2)")


async def run_round(scope):
    phase("1. Cartographer — 4-Axis Domain Extraction")
    cart_prompt = f"""You are executing Round {round_number} as **Agent 1: The Cartographer**.
Do NOT edit files on disk yourself; return the validated JSON object via `finish`.

## Focus
{focus}
Target roughly {target_entries} distinct primary-literature cases strictly inside domain(s): {domains_str}. Do NOT pull off-topic domains outside {domains_str}.
Start assigning sequential mechanism IDs at `M{next_m_num:03d}`.

## Your Specification
{cart_spec}

## Study Protocol
{protocol_text}

## Prior Mechanism Index (do not duplicate; full JSON at `{LEDGER_PATH}`)
{prior_m_index}

## Prior Counter-Example Index (full JSON at `{COUNTER_PATH}`)
{prior_c_index}
"""
    cart_out = await agent(
        cart_prompt,
        schema=cart_schema,
        role="Agent 1: The Cartographer",
        type_name="self",
        model=model_tier,
    )
    log(f"Cartographer returned {len(cart_out.get('entries', []))} mechanism cases.")

    phase("2. Blind-Spot Hunter — Adversarial Counter-Examples")
    hunt_prompt = f"""You are executing Round {round_number} as **Agent 2: The Blind-Spot Hunter**.
Do NOT edit files on disk yourself; return the validated JSON object via `finish`.

## Focus
Attack Agent 1's Round {round_number} cases and emerging cross-domain pattern using primary empirical literature.
Start assigning sequential counter-example IDs at `C{next_c_num:03d}`.

## Your Specification
{hunt_spec}

## Study Protocol
{protocol_text}

## Agent 1 Round {round_number} Output (FULL JSON)
{json.dumps(cart_out, indent=2)}

## Prior Mechanism Index (full JSON at `{LEDGER_PATH}`)
{prior_m_index}

## Prior Counter-Example Index (do not duplicate; full JSON at `{COUNTER_PATH}`)
{prior_c_index}
"""
    hunt_out = await agent(
        hunt_prompt,
        schema=hunt_schema,
        role="Agent 2: The Blind-Spot Hunter",
        type_name="self",
        model=model_tier,
    )
    log(f"Blind-Spot Hunter returned {len(hunt_out.get('counterexamples', []))} counter-examples.")

    # Write staging file so Agent 3 can inspect anything directly without oversized inline prompts
    staging_path.write_text(
        json.dumps({"round": round_number, "cartographer_output": cart_out, "blind_spot_hunter_output": hunt_out}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    phase("3. Synthesizer — Physics & Information-Theory Bridge")
    synth_prompt = f"""You are executing Round {round_number} as **Agent 3: The Synthesizer**.
Do NOT edit files on disk yourself; return the validated JSON object via `finish`.

## IMPORTANT — Zero-Truncation Input Strategy
Only compact indexes of prior rounds plus the FULL JSON of Round {round_number} are inlined below so nothing is truncated.
If you need exact verbatim stats from any prior case or counter-example, call `read_file` on:
- `{LEDGER_PATH}`
- `{COUNTER_PATH}`
- `{staging_path}`

## Your Specification
{synth_spec}

## Study Protocol
{protocol_text}

## Prior Mechanism Index (Rounds < {round_number})
{prior_m_index}

## Prior Counter-Example Index (Rounds < {round_number})
{prior_c_index}

## Round {round_number} Agent 1 Output (FULL JSON)
{json.dumps(cart_out, indent=2)}

## Round {round_number} Agent 2 Output (FULL JSON)
{json.dumps(hunt_out, indent=2)}

## Prior Synthesis Log Tail
{synth_log_tail}
"""
    synth_out = await agent(
        synth_prompt,
        schema=synth_schema,
        role="Agent 3: The Synthesizer",
        type_name="self",
        model=model_tier,
    )
    log("Synthesizer completed Round " + str(round_number) + " synthesis.")
    return cart_out, hunt_out, synth_out, tokens_used(scope)


try:
    cart_out, hunt_out, synth_out, usage = await with_budget(
        run_round,
        max_agents=5,
        max_seconds=1800,
    )
except BudgetExceeded as exc:
    log(f"Workflow stopped by budget limit: {exc}")
    raise

phase("4. Persist Ledgers, Case Log & Round Report")
ledger.setdefault("entries", []).extend(cart_out.get("entries", []))
counter_reg.setdefault("entries", []).extend(hunt_out.get("counterexamples", []))

LEDGER_PATH.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
COUNTER_PATH.write_text(json.dumps(counter_reg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

counters_by_mid = {}
for ce in hunt_out.get("counterexamples", []):
    for mid in ce.get("target_mechanism_ids", []):
        counters_by_mid.setdefault(mid, []).append(ce)

case_md = CASE_LOG_PATH.read_text(encoding="utf-8")
placeholder = "*(Round 1 entries will be appended below.)*"
if placeholder in case_md:
    case_md = case_md.replace(placeholder, "").rstrip() + "\n\n"
blocks = [f"<!-- Round {round_number:02d} -->\n"]
for entry in cart_out.get("entries", []):
    blocks.append(format_case_markdown(entry, counters_by_mid.get(entry.get("id"), [])))
CASE_LOG_PATH.write_text(case_md + "\n".join(blocks) + "\n", encoding="utf-8")

REPORTS_DIR.mkdir(parents=True, exist_ok=True)
report_path = REPORTS_DIR / f"round_{round_number:02d}.md"
report_md = format_round_report(round_number, focus, cart_out, hunt_out, synth_out, counters_by_mid)
report_path.write_text(report_md, encoding="utf-8")

row = (
    f"| {round_number} | {one_line(focus, 50)} | {len(cart_out.get('entries', []))} "
    f"| {len(hunt_out.get('counterexamples', []))} "
    f"| {one_line(synth_out.get('surviving_candidate_invariant', ''), 80)} "
    f"| {one_line(synth_out.get('structural_vs_dynamical_verdict', ''), 60)} "
    f"| See [round_{round_number:02d}.md](../reports/round_{round_number:02d}.md) |"
)
sl_text = SYNTH_LOG_PATH.read_text(encoding="utf-8")
synth_placeholder = "*(Round 1 synthesis will be appended below.)*"
if synth_placeholder in sl_text:
    sl_text = sl_text.replace(synth_placeholder, "").rstrip() + "\n\n"
marker = "\n---\n\n## Round Details"
if marker in sl_text:
    head, tail = sl_text.split(marker, 1)
    sl_text = head.rstrip() + "\n" + row + marker + tail
else:
    sl_text = sl_text.rstrip() + "\n" + row + "\n"

detail = (
    f"\n### Round {round_number:02d} Synthesis\n"
    f"- **Report:** [round_{round_number:02d}.md](../reports/round_{round_number:02d}.md)\n"
    f"- **Surviving Candidate Invariant:** {synth_out.get('surviving_candidate_invariant', '')}\n"
    f"- **Structural vs. Dynamical Verdict:** {synth_out.get('structural_vs_dynamical_verdict', '')}\n"
    f"- **4-Axis Decoupling Summary:** {synth_out.get('axis_decoupling_matrix_summary', '')}\n"
    f"- **Classical vs. Non-Classical Summary:** {one_line(synth_out.get('classical_phase_transition_assessment', ''), 220)} | {one_line(synth_out.get('nonclassical_quantum_assessment', ''), 220)}\n"
)
SYNTH_LOG_PATH.write_text(sl_text.rstrip() + "\n" + detail + "\n", encoding="utf-8")

# Clean up staging file after successful persistence
if staging_path.exists():
    staging_path.unlink()

log(
    f"Round {round_number:02d} persisted: +{len(cart_out.get('entries', []))} cases, "
    f"+{len(hunt_out.get('counterexamples', []))} counter-examples. "
    f"Report: {report_path}. Tokens used: {usage.get('total_tokens', 0)}"
)
