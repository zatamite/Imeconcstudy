# Consciousness & Emergence of Self Study (`Imeconcstudy`)

A structured, adversarial 3-agent research workspace investigating the emergence and disappearance of unified, self-boundarying experience across **developmental**, **pharmacological/clinical**, and **minimal biological** systems.

## Core Inquiry & Seed Question

- **Core Inquiry:** Across radically different scales and states, what physical or informational shift forces a system to transition from simply processing signals to unified, self-boundarying experience?
- **Working Seed Question:** Across infant development, propofol/ketamine anesthesia, and minimal animal connectomes, what is the single structural feature that disappears every time unified awareness stops—and reappears the moment it returns?

## 4-Axis Multimodal Evaluation Rubric (0–3 Scale)

| Axis | Key Field | 0 -> 3 Summary |
| :--- | :--- | :--- |
| 1. Recurrence & Feedback Density | `recurrence_feedback_density` | Feed-forward reflex -> Long-range high-integration recurrent feedback (high PCI) |
| 2. Global Integration / Bottleneck | `global_integration_bottleneck` | Siloed modules -> Single unified global workspace ("ignition") |
| 3. Boundary Maintenance ("ME"-ness) | `boundary_maintenance_me` | Pure I/O -> Homeostatic tagging -> Efference copy -> Persistent predictive self-model |
| 4. Transition Signature | `transition_signature` | Smooth linear -> Graded dampening -> Hysteresis/metastable -> Sharp phase transition / criticality |

*Unmeasured axes are recorded as `null` (`N/A /3` in Markdown) rather than guessed.*

## Triangulation Domains

1. `developmental` — **Developmental (Ramp-Up):** Infants / Embryos
2. `pharmacological_clinical` — **Pharmacological & Clinical (Breakdown / Decoupling):** Propofol/ketamine anesthesia, psychedelics, neurological edge cases
3. `minimal_biological` — **Minimal Biological Systems (The Lower Floor):** Connectomes, insects, plants, unicellular edge cases

## Workspace Layout

- `protocol.md` — Authoritative research protocol, rubric, premise-audit guardrails, and evidentiary rules.
- `schema/study_schema.json` — Strict Draft 2020-12 JSON Schema for all 3 agent outputs and registries.
- `agents/` — Role specifications:
  - `cartographer.md` (Agent 1: The Cartographer)
  - `blind_spot_hunter.md` (Agent 2: The Blind-Spot Hunter)
  - `synthesizer.md` (Agent 3: The Synthesizer)
- `data/` — Persistent study state:
  - `mechanism_ledger.json` — Structured `M###` case entries
  - `counterexample_registry.json` — Structured `C###` counter-example entries
  - `case_log.md` — Human-readable log using the exact Case Log Template
  - `synthesis_log.md` — Cumulative round overview & synthesis trail
- `reports/` — Full Markdown reports per round (`round_01.md`, ...).
- `workflows/run_round.py` — Automated sequential `run_workflow` script (`Agent 1 -> Agent 2 -> Agent 3 -> Persist`).

## Two Ways to Run Rounds

### 1. Automated Full Round (`run_workflow`)
Ask the assistant to run `workflows/run_round.py` (optionally overriding `round_number`, `focus`, `entries_per_domain`, or `model`). It executes Agents 1 → 2 → 3 sequentially, appends to both JSON registries, formats every new case into `data/case_log.md` using the exact template, updates `data/synthesis_log.md`, and writes `reports/round_XX.md`.

### 2. Manual / Interactive Subagents
Invoke the registered live subagents one at a time in this conversation:
- `cartographer` (Agent 1)
- `blind_spot_hunter` (Agent 2)
- `synthesizer` (Agent 3)

## Built-In Methodological Guardrails
- **Premise Audit (`level` tag):** Every case separates `anatomical_substrate` (physical wiring), `effective_topology` (active directed loops), and `dynamical_regime` (criticality/metastability/ignition).
- **No Score Padding:** Unmeasured rubric axes stay `null` / `N/A /3`.
- **Primary Literature Only:** Agents 1 & 2 verify real citations via the installed Scientific Literature plugin skills (PubMed, OpenAlex, Europe PMC, bioRxiv, arXiv, Citation Checker).
- **Physics Anti-Handwaving:** Agent 3 separates classical phase transitions / SOC / $\Phi$ from non-classical / quantum-information hypotheses with explicit decoherence-timescale accounting and discriminating predictions.
