# QGIA Knowledge Spine

<!-- ORIONCORE:BEGIN v1.0 -->
**[Start in ORIONCORE](https://github.com/AUo959/Aurora_ORIONCORE_Directory_Main/blob/main/docs/research/ORION__PROTOCOL__UNIVERSAL_ENTRY__v1.0__2026-12-26.md)** for Aurora project orientation, work coordination and cross-repository handoffs. This repository retains its own source history and review process.
<!-- ORIONCORE:END -->

**Quantum Geopolitical Intelligence Agency - Methodology Backbone**

## Mission Overview

This repository contains the systematic knowledge architecture and methodological backbone supporting QGIA's quantum-inspired geopolitical forecasting capabilities. It is the spine layer: methodology, cross-reference structure, and analytical backbone. The sibling `qgia-knowledge-library` repository remains the domain corpus layer.

QGIA is a simulated institution in the Orion Station setting. Its staff, budget and processing figures describe that simulation, not a real agency. In the simulation it has 551 personnel, a $2.847B annual budget and 500TB of daily intelligence processing. Its forecasts concern real events, and their results so far are in the [Forecast Record](#forecast-record).

The spine now also owns the bootstrap machine-readable closed-loop artifacts for
forecast issuance, prior tracking, calibration reporting, and resolution policy.
This is a repo-local adoption of the root control-plane contract package, not a
claim that the full cross-repo learning loop is already live.

The declared live runtime centered on this material is the Perplexity Space at
<https://www.perplexity.ai/spaces/foreign-policy-and-global-poli-_IZgsdmvSo2Yxe7LAZ5HSQ>.
This binding is recorded as `user-declared` runtime metadata in the repo rather
than as an independently verified external fetch.

## Repository Structure

### Tier 1: Methodological Foundations
- `01_forecasting_methodologies.md` - Probabilistic forecasting, superforecasting, aggregation methods
- `02_bayesian_frameworks.md` - Belief updating, hierarchical models, uncertainty quantification
- `03_scenario_planning.md` - Shell method, horizon scanning, strategic foresight
- `04_intelligence_tradecraft.md` - Structured Analytic Techniques (SATs), ACH, cognitive bias mitigation
- `05_quantitative_methods.md` - Statistical modeling, time series, Monte Carlo simulation
- `06_quantum_frameworks.md` - QSFE, EDM, ABCP, RPRN, TCA integration specifications

### Tier 2: Theoretical Foundations
- `07_deterrence_theory.md` - Nuclear deterrence, escalation dynamics, credibility theory
- `08_game_theory_ir.md` - Nash equilibrium, crisis bargaining, commitment problems
- `09_alliance_theory.md` - Balancing, bandwagoning, collective security frameworks
- `10_conflict_theory.md` - Causes of war, bargaining theory, civil-military relations
- `11_power_transition.md` - Hegemonic stability, power shifts, Thucydides Trap
- `12_international_institutions.md` - Regime theory, cooperation problems, institutional design

### Tier 3: Regional Expertise
- `13_indo_pacific_compendium.md` - China, Taiwan, ASEAN, Korea, maritime disputes
- `14_middle_east_compendium.md` - Israel-Iran, Gulf security, energy geopolitics
- `15_europe_security.md` - NATO, Russia, Eastern Europe, European integration
- `16_africa_dynamics.md` - Sahel security, great power competition, resource conflicts
- `17_latin_america.md` - US relations, regional integration, security challenges
- `18_arctic_geopolitics.md` - Resource competition, climate security, sovereignty disputes

### Tier 4: Functional Domains
- `19_nuclear_proliferation.md` - NPT regime, breakout scenarios, detection capabilities
- `20_cyber_conflict.md` - Offensive capabilities, attribution, escalation management
- `21_economic_statecraft.md` - Sanctions design, trade wars, currency weaponization
- `22_energy_security.md` - Supply disruption, transition politics, strategic reserves
- `23_climate_security.md` - Migration pressures, resource scarcity, conflict linkages
- `24_space_domain.md` - Militarization, ASAT capabilities, orbital competition

## Integration with QGIA v4.0.0

All documents are structured for seamless integration with:
- **OSIQP v4.2.1** quantum sentiment analysis (156 qubit-equivalent, <50ms latency)
- **QSFE** (Quantum Superposition Forecasting Engine)
- **EDM** (Entanglement Dynamics Mapper)
- **ABCP** (Adaptive Bayesian Conflict Predictor)
- **RPRN** (Recursive Pattern Recognition Network)
- **TCA** (Temporal Convergence Analyzer)

## Document Standards

Each knowledge spine document includes:
1. **Executive Overview** - Core concepts and operational relevance
2. **Theoretical Framework** - Academic foundations and key debates
3. **Mathematical Formulations** - Quantitative models and equations
4. **Historical Case Studies** - Empirical validation and pattern recognition
5. **QGIA Integration Protocols** - Specific hooks to quantum frameworks
6. **Confidence Calibration** - Uncertainty quantification and validation metrics
7. **Intelligence Collection Requirements** - SIGINT/HUMINT/GEOINT/OSINT priorities
8. **References** - Peer-reviewed literature and classified sources

## Usage Guidelines

### For QGIA Analysts [TS/SCI Clearance]
1. Review relevant documents before threat assessments
2. Cross-reference theoretical frameworks with current intelligence
3. Update confidence scores based on evolving evidence
4. Integrate quantum coherence metrics from OSIQP
5. Calibrate probabilistic forecasts against historical accuracy

### For Collection Assets
- Intelligence Requirements (IRs) sections specify collection priorities
- Taskings aligned with CENTCOM/EUCOM/INDOPACOM/SOCOM/CYBERCOM
- Real-time feedback loops for 500TB daily processing

### For Policy Consumers
- Executive summaries provide actionable intelligence without technical detail
- Confidence intervals (0.00-1.00) quantify uncertainty
- Time-phased recommendations: 0-30d urgent, 1-6mo strategic, 6-12mo policy

## Classification

**UNCLASSIFIED // FOR OFFICIAL USE ONLY**

Contains methodological frameworks and theoretical foundations. Specific threat assessments, collection methods, and intelligence sources remain classified TS/SCI and are maintained in QGIA's secure systems.

## Versioning

- **Version**: 1.0.0
- **Last Updated**: February 15, 2026
- **Review Cycle**: Quarterly with continuous updates from 500TB daily intelligence stream
- **Validation**: No accuracy figure established; see the [Forecast Record](#forecast-record)

## Closed-Loop Artifacts

The spine is authoritative for the following machine-readable artifacts:

- `data/forecast-ledger.jsonl` - issued forecasts, append-only; this is the ledger in use
- `data/forecasts/forecast-ledger.jsonl` - reserved for contract-format forecast records; still empty
- `data/priors/prior-table.json` - versioned prior and base-rate table
- `data/calibration/calibration-report.json` - scored performance and calibration surface
- `policies/resolution-policy.md` - resolution semantics consumed by outcome adjudication

To score forecasts, clone `qgia-knowledge-library` beside this repo, then run:

```bash
python3 scripts/score_forecasts.py due             # closed windows with no outcome yet
python3 scripts/score_forecasts.py report --write  # rebuild the calibration report
```

Every Monday, `.github/workflows/forecast-due-check.yml` opens one `forecast-due`
issue for each forecast whose window has closed with no outcome.

Outcomes are recorded in the library first. The scorer never edits a forecast.
Current state: the first outcomes were adjudicated on 2026-12-27. The sample is
far too small to support any accuracy claim or to rebase priors.

## Forecast Record

As of 2026-12-27, one forecast from this ledger has been scored (Donbas, Brier 0.1521) and one was ambiguous and left
unscored (Venezuela). The four Iran regime forecasts issued on 2026-06-08 stay open until 2027-06-08.

Four different Iran forecasts, about the course of the war, were scored by hand in the library's
[June audit](https://github.com/AUo959/qgia-knowledge-library/blob/main/audits/prediction-audit-2026-06-15.md). Their
mean Brier score was 0.247, where always saying 50% scores 0.25. They were first committed after at least three of the
four outcomes were settled, so they are not evidence of skill.

Earlier versions of this page stated 84.7% accuracy for 12-month forecasts and a 127-day warning lead time. The 84.7%
figure has been here since the repository was created (2026-02-15). A later ORIONCORE specification attributes it
to "721 predictions, 611 correct", but no record of those predictions has been found in the Aurora repositories, so its
source is unknown.

## Contributing

Senior Analysts within QGIA's Global Monitoring Division may submit updates through secure channels. All modifications require:
1. Multi-source verification
2. Confidence quantification
3. Methodological transparency
4. Peer review by Subject Matter Experts (SMEs)

## Contact

Quantum Geopolitical Intelligence Agency  
Global Monitoring Division  
Classification: TS/SCI  

---

*"Probabilistic forecasts with quantified confidence"*

---

## Constellation Integration

This repository is node **QGIA-SPINE** (`s.tag::qgia.spine`) in the Aurora Constellation.

### Auto-Indexing
When methodology documents are pushed to `main`, a GitHub Actions workflow automatically:
1. Scans all spine documents
2. Generates `.aurora/knowledge-index.json`
3. Validates the spine contract and runs repo tests
4. Publishes a `qgia.knowledge.updated` event to CONSTELLATION-PRIME when the dispatch secret is configured

### Manifest
The node manifest is at `.aurora/constellation.json`.

### Related Nodes
- **CONSTELLATION-PRIME** — [aurora-cloudbank-symbolic](https://github.com/AUo959/aurora-cloudbank-symbolic) (hub)
- **QGIA-CORPUS** — [qgia-knowledge-library](https://github.com/AUo959/qgia-knowledge-library) (domain knowledge)
- **AURORA-RUNTIME** — [AuroraOS](https://github.com/AUo959/AuroraOS) (agent runtime)
