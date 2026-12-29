# Consciousness & Emergence of Self Study — Research Protocol (v2.0)

## Core Inquiry

> "Across radically different scales and states, what physical or informational shift forces a system to transition from simply processing signals to unified, self-boundarying experience?"

## Working Seed Question (Falsifiable)

> "Across infant development, propofol/ketamine anesthesia, and minimal animal connectomes, what is the single structural feature that disappears every time unified awareness stops—and reappears the moment it returns?"

---

## 1. The 4-Axis Multimodal Evaluation Rubric (0–3 Scale)

Every case study, brain scan, drug state, or connectome pulled by the agents MUST be scored strictly against these four axes. If a primary study does **not** directly measure or cleanly constrain an axis, record **`null`** (`evidence_basis: "not_measured"`, rendered as `N/A /3` in Markdown)—**never pad or guess unmeasured scores**.

| Axis | 0: Absent / Pure Reflex | 1: Local / Proto-Loop | 2: Coupled / Emerging | 3: Unified / Critical |
| :--- | :--- | :--- | :--- | :--- |
| **1. Recurrence & Feedback Density** (`recurrence_feedback_density`)<br>*(Does it loop back to update itself?)* | Strictly feed-forward / one-way reflex arc (e.g., thermostat, basic knee-jerk). | Local closed-loop correction; immediate feedback adjusts next micro-action, no deep memory. | Multi-layer recurrence; short-range and mid-range loops modulate signal gain and timing. | Long-range, high-integration recurrent feedback (e.g., intact thalamocortical loops); high Perturbational Complexity Index (PCI). |
| **2. Global Integration / Bottleneck** (`global_integration_bottleneck`)<br>*(Is there a shared stage?)* | Siloed modules operating independently with no shared broadcast (e.g., cerebellar processing). | Weak cross-talk between neighboring subsystems; fragmented processing. | Partial or competing broadcasts (e.g., split-brain hemispheres, drowsy/transition states). | Single unified global workspace ("ignition"); sensory, memory, and motor systems share one real-time state. |
| **3. Boundary Maintenance ("ME"-ness)** (`boundary_maintenance_me`)<br>*(Does it separate self-action from world?)* | No self/world distinction; pure input-output reaction to external stimuli. | Basic homeostatic tagging (hunger, damage, internal state tracking). | Active sensorimotor gating; distinguishes self-generated movement from external noise (efference copy). | Persistent, predictive self-model over time; tracks itself as the causal actor in the environment. |
| **4. Transition Signature** (`transition_signature`)<br>*(How does it turn on/off?)* | Smooth linear scaling; behaves identically regardless of density or energy. | Graded dampening; activity fades gradually without a sharp behavioral cliff. | Hysteresis or metastable switching; system flickers between states near a threshold. | Sharp phase transition / criticality; macroscopic state snaps on/off across a narrow control parameter. |

---

## 2. Triangulation Domains (Preventing Blind Spots)

Every candidate mechanism must be tested across all three domains to expose hidden biases:

| Domain ID | Label | Scope, Blind Spot Exposed & Key Signals |
| :--- | :--- | :--- |
| `developmental` | **Developmental (Ramp-Up)** | **Systems:** Infants / Embryos.<br>**Tests:** What hardware has to turn on *first* for unified experience to emerge.<br>**Blind Spot Exposed:** Adult-human bias.<br>**Key Signals:** Onset of thalamocortical loops, predictive surprise responses, early sensorimotor self-mapping. |
| `pharmacological_clinical` | **Pharmacological & Clinical (Breakdown / Decoupling)** | **Systems:** Anesthesia (propofol/ketamine), Psychedelics, Neurological Edge Cases.<br>**Tests:** How a working system breaks apart, dims, or loses its narrator.<br>**Blind Spot Exposed:** Confusing "lights out" (loss of awareness) with "no narrator" (ego dissolution).<br>**Key Signals:** Breakdown of long-range cortical feedback vs. preserved local firing; PCI collapse under propofol vs. preserved complexity under ketamine or psychedelics. |
| `minimal_biological` | **Minimal Biological Systems (The Lower Floor)** | **Systems:** Connectomes, Insects, Plants (and unicellular edge cases).<br>**Tests:** The minimum architecture required for agency, valence, and boundarying.<br>**Blind Spot Exposed:** Assuming a human neocortex is required for basic awareness.<br>**Key Signals:** Closed-loop error correction, graded inhibition, endogenous reward/punishment gating (e.g., mushroom body loops, root-system signaling). |

---

## 3. Core Methodological Guardrails

### 3.1 Premise Audit: Anatomical vs. Effective Topology vs. Dynamical Regime
The working seed question asks for "the single structural feature." Physical connectome wiring (axons, tracts, synaptic anatomy) does **not** vanish under propofol anesthesia, yet unified awareness does. Therefore every mechanism entry MUST tag its `level`:
1. **`anatomical_substrate`** — Physical wiring, tracts, cell types, nuclei, cortical/pallial/central-complex/plant-vascular architecture.
2. **`effective_topology`** — Directed functional coupling, re-entrant feedback loops, gating motifs, and hub routing transiently active *on* a physical substrate.
3. **`dynamical_regime`** — Macroscopic operating regime: criticality, metastability, nonlinear ignition threshold, hysteresis, causal integration/differentiation balance.

Agents 2 & 3 must explicitly test whether a single structural invariant exists across all three domains, or whether the true invariant is a **multiply realizable dynamical regime** (or decoupling across the 4 axes).

### 3.2 No Score Padding (`null` / `N/A`)
When a cited paper does not measure a rubric axis (for example, an EEG PCI anesthesia study that never assays efference copy or self-modeling), record `score: null` and `evidence_basis: "not_measured"`. Rendered Markdown displays `N/A /3`. Distinguish `direct_measurement`, `inferred_from_paradigm`, and `not_measured`.

### 3.3 Evidentiary Contract (Agents 1 & 2)
- Every mechanism entry (`M###`) and counter-example (`C###`) MUST cite a real primary empirical study or rigorously grounded preprint with `authors`, `year`, `title`, `identifier` (DOI, PMID, PMCID, arXiv ID, or bioRxiv ID), and `source_db`.
- Never fabricate quantitative values; use `"not_reported_in_abstract"` when full text is unavailable.
- Use the installed **Scientific Literature** plugin skills at `C:\Users\zatam\.gemini\config\plugins\scientific-literature\skills\`:
  - `pubmed_database`
  - `literature_search_openalex`
  - `literature_search_europepmc`
  - `literature_search_biorxiv`
  - `literature_search_arxiv`
  - `paper_finder`
  - `citation_checker`
- Every Agent 1 entry MUST state an explicit `falsification_condition`.
- Every Agent 2 counter-example MUST target specific `mechanism_id` values (or emerging cross-domain claims), explain `rubric_decoupling` across all 4 axes, and grade `threat_level` honestly (`fatal_to_claim | requires_narrowing | boundary_condition | methodological_artifact`).

### 3.4 Physics & Information-Theory Discipline (Agent 3)
- Compare **classical** frameworks (self-organized criticality, first/second-order phase transitions, bifurcations/hysteresis, percolation, classical causal emergence, classical $\Phi$ / Integrated Information) against **non-classical / quantum-information** hypotheses (coherence, entanglement, contextuality, microtubule/spin/anesthetic-pocket mechanisms).
- **Anti-handwaving rule:** Never equate subjective "irreducibility," "unity," or "ME"-ness with quantum mechanics without a concrete physical mechanism linking micro-state dynamics to macroscopic neural/biological observables.
- **Timescale & decoherence accounting:** Explicitly compare coherence/interaction timescales against the warm, wet biological environment (~293–310 K) and millisecond-to-second behavioral/transition timescales.
- **Discriminating predictions:** Every round MUST yield at least one falsifiable prediction specifying `prediction`, `favors_classical_if`, `favors_nonclassical_if`, and `feasible_test`.

---

## 4. Exact Case Log Template

Every mechanism logged into `data/case_log.md` uses this exact format:

```markdown
### Case: [Name of Study / State / Organism]
* **Domain:** [Developmental | Pharmacological/Clinical | Minimal Biological]
* **Rubric Scores:** Recurrence: `/3` | Global Integration: `/3` | Boundary Maintenance: `/3` | Transition Signature: `/3`
* **Key Evidence / Metric:** (e.g., fMRI, EEG/PCI, connectome loop, behavioral assay)
* **What Disappeared / Appeared at the Threshold:**
* **Counter-Example / Blind Spot Triggered:**
* **Cross-Reference Link:** (Connects to which other case?)
```

---

## 5. Adversarial Round Cadence

1. **Agent 1 — The Cartographer:** Pulls concrete primary mechanisms across all 3 triangulation domains and scores them strictly on the 4-Axis Rubric (`0–3` or `null`), zero speculation.
2. **Agent 2 — The Blind-Spot Hunter:** Hunts primary-literature counter-examples that break Agent 1's patterns or decouple the 4 axes.
3. **Agent 3 — The Synthesizer:** Reconciles 4-axis decouplings across domains, tests classical phase transitions / $\Phi$ vs. non-classical/quantum-information properties, produces discriminating predictions, and issues Round `N+1` queries.
4. **Persist & Report:** Update `data/mechanism_ledger.json`, `data/counterexample_registry.json`, `data/case_log.md`, `data/synthesis_log.md`, and `reports/round_XX.md`.
