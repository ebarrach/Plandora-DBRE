# Plandora DBRE — Database Reverse Engineering

Plandora DBRE is a database reverse engineering and assessment project carried out at the **University of Namur (UNamur)**. It reconstructs the schemas of the Plandora application, locates the SQL embedded in its Java code, estimates the impact of schema changes and assesses the quality of the database and of the code that uses it.

**Academic project — INFOM218.** The analysis is static and documentary: no live Plandora database was queried and the application was not run.

[![Reference integrity](https://github.com/ebarrach/Plandora-DBRE/actions/workflows/reference-integrity.yml/badge.svg?branch=develop)](https://github.com/ebarrach/Plandora-DBRE/actions/workflows/reference-integrity.yml)
[![Branch policy](https://github.com/ebarrach/Plandora-DBRE/actions/workflows/branch-policy.yml/badge.svg)](https://github.com/ebarrach/Plandora-DBRE/actions/workflows/branch-policy.yml)

[GitHub Actions](https://github.com/ebarrach/Plandora-DBRE/actions) · [Technical index](results/TECHNICAL-INDEX.md) · [Validated scope](method/analysis/SCOPE.md) · [Environment](method/implementation/ENVIRONMENT.md) · [Contribution guide](CONTRIBUTING.md)

> **CI note:** the badges report the integrity of the committed Plandora reference and the branch policy. They do not validate the analysis results, which have their own scripts (see [Tests and validation](#tests-and-validation)).

## Project description

- **Project name:** Plandora DBRE
- **Project type:** database reverse engineering and evolution study / academic project
- **Institution:** University of Namur — Faculty of Computer Science
- **System studied:** [Plandora](https://sourceforge.net/projects/plandora/), a Java project management application
- **Reference version:** SVN revision 348, kept in `code/plandora/reference/r348/`
- **Validated scope:** 24 of the 83 MySQL tables, covering projects, requests, tasks, resource allocation, capacity planning and history
- **Core technologies:** Java/JDBC, MySQL, Python, SQLInspect, DB-MAIN, MySQL Workbench and REA

## Results at a glance

| Step | Question | Main result | Report |
| --- | --- | --- | --- |
| J1 | What is the schema? | 24 tables, 175 columns, 39 internal and 30 boundary foreign keys; physical, logical and conceptual schemas | [Schemas](results/step-1/J1-report.md) |
| J1 | Can foreign keys be found again from the queries? | 24 of 39 found: precision 60%, recall 61.54% | [Rediscovery](results/step-1/completion/README.md) |
| J2 | Where does the code use the database? | 503 of 728 SQLInspect query variants touch the scope, at 215 code locations; 61 more accesses found manually | [Statistics and logical subschema](results/step-2/statistics/J2_3_report.md) |
| J2 | Which columns are used? | 168 of 175 columns have an established static use | [Consolidation](results/step-2/completion/README.md) |
| J3 | What would a schema change break? | 10 distinct evolution scenarios and 1,253 structured evidence rows | [Scenarios](results/step-3/Step3_rapport.md) · [Register](results/step-3/completion/README.md) |
| J4 | How good are the schema and the code? | Strengths, weaknesses and prioritised recommendations | [Schema](results/step-4/schema-quality/J4_1_schema_quality.md) · [Code](results/step-4/code-quality/J4_2_code_quality_report.md) · [Priorities](results/step-4/recommendations/J4_3_recommendations.md) |
| Bonus A | How did the system evolve? | Revisions r120, r250, r348 and r350 compared, with a comment on overall quality | [Comparison](results/bonus-a/README.md) |
| Bonus B | Does the method extend to more tables? | 9 cost and invoicing tables added (33 in total); 233 of 240 columns used | [Extension](results/bonus-b/README.md) |

The [technical index](results/TECHNICAL-INDEX.md) links each requirement to its evidence and lists the commands that were run.

## Method

```mermaid
flowchart TD
    R["Plandora r348 — DDL, Java, reports"]
    R --> J1["J1 — physical, logical and conceptual schemas"]
    R --> S["SQLInspect exports"]
    R --> C["Manual review and complementary extraction"]
    S --> J2["J2 — SQL accesses and logical subschema"]
    C --> J2
    J1 --> J2
    J1 --> J3["J3 — impact of evolution scenarios"]
    J2 --> J3
    J1 --> J4["J4 — quality and recommendations"]
    J2 --> J4
    J3 --> J4
    H["r120, r250, r350"] --> A["Bonus A — evolution"]
    R --> A
    J2 --> B["Bonus B — 33 tables"]
```

Three rules apply to every result:

- **Traceability:** a finding gives its revision, file path and line numbers.
- **Separate sources:** SQLInspect exports stay apart from the manual review and the complementary, partly AI-assisted, analysis.
- **Explicit status:** observed facts, inferred relationships and open hypotheses are kept distinct.

## Project structure

```text
Plandora-DBRE/
├── .github/                 Workflows and pull request template
├── code/
│   ├── plandora/reference/  Plandora r348, never modified
│   ├── experiments/         Historical revisions used by Bonus A
│   ├── external/rea/        REA, pinned as a Git submodule
│   ├── scripts/             J2 and J4 analysis scripts
│   └── tools/
│       ├── environment/     REA installation on Windows
│       ├── extraction/      SQL extraction and history comparison
│       ├── impact/          J3 impact matrix
│       ├── schema/          J1 schema generation
│       └── validation/      Checks on the reference and results
├── doc/                     Reserved for the report, guides and slides
├── legal/                   Provenance and checksum manifests
├── method/                  Scope, design notes and environment
├── planning/                Milestones
├── results/
│   ├── step-1/ … step-4/    Deliverables J1 to J4
│   ├── bonus-a/             Comparison of four revisions
│   ├── bonus-b/             Extension to 33 tables
│   └── TECHNICAL-INDEX.md   Requirements, evidence and commands
├── AGENTS.md                Working rules for the analysis
├── CONTRIBUTING.md
├── structure.txt            Directory reference
└── README.md
```

The tree summarises the main components and is not an exhaustive listing.

## Getting started

### Requirements

- Git, and Python 3 (the recorded runs used Python 3.12.10).
- PyMuPDF, for the J1 validation and the optional rendering of figures.
- PowerShell and Subversion, only to acquire the historical revisions again.
- Node.js, only to install REA; see [REA integration](method/implementation/REA.md) for the accepted versions.

The results can be read directly on GitHub without installing anything.

### Clone the repository

```sh
git clone --recurse-submodules https://github.com/ebarrach/Plandora-DBRE.git
cd Plandora-DBRE
python -m pip install pymupdf
```

### Regenerate the consolidated results

From the repository root, in this order:

```sh
python -B code/tools/extraction/mission.py --root . --output results
python -B code/tools/impact/mission_j3.py --root . --results results
python -B code/tools/validation/mission_validate.py --root . --results results
```

These commands rewrite files in `results/`. Review `git diff` before committing. They read the existing SQLInspect exports and do not run SQLInspect.

> **Warning:** do not run the original Ant build inside `code/plandora/reference/`. It deletes build and deployment directories. Use a copy under `code/experiments/`, as explained in the [environment notes](method/implementation/ENVIRONMENT.md).

## Tests and validation

```sh
python -B code/tools/validation/reference_manifest.py
python -B code/tools/validation/j1_validate.py
python -B code/tools/validation/mission_validate.py --root . --results results
```

| Script | What it checks | Expected result |
| --- | --- | --- |
| `reference_manifest.py` | Committed Plandora files against their SHA-256 manifest | 1,531 files; none missing, extra or changed |
| `j1_validate.py` | J1 inventory, foreign keys and schema files | Ends without an assertion error |
| `mission_validate.py` | Observation IDs, columns, J3 evidence, links and historical checksums | 908 IDs, 240 columns, 1,253 J3 rows, 10 scenarios, 4 manifests |

## CI and branches

| Workflow | Triggers | Check |
| --- | --- | --- |
| [`reference-integrity.yml`](.github/workflows/reference-integrity.yml) | Push and pull requests on `develop` or `main` | The Plandora reference matches its manifest |
| [`branch-policy.yml`](.github/workflows/branch-policy.yml) | Pull requests to `main`; manual dispatch | Only `develop` can be proposed to `main` |

Work starts on a branch created from `develop` and returns to `develop` through a pull request. `main` receives `develop` through a reviewed pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Current limitations

- **Static analysis:** some SQL is built at runtime or stored in configuration. Its actual use cannot be established from the sources alone.
- **Evolution scenarios:** they were studied on paper. No migration was run.
- **Bonus A:** the Java comparison covers six DAO files and cannot be generalised to the whole application.
- **Bonus B:** the technical work is complete, but the 33-table scope still awaits confirmation by the teaching team.
- **Reference:** the Git snapshot is not certified byte-identical to a fresh SVN export; see [source provenance](legal/PROVENANCE.md).

## Academic context

Plandora DBRE is developed at the **University of Namur (UNamur)** for the INFOM218 course.

### Authors

- Esteban BARRACHO
- Nurasyl DULATULY
- Jonathan KONDOLI NKEBI
- Taj Eddine TEMSAMANI BOUAZZA

## License and contributions

This repository has no `LICENSE` file yet, so no reuse licence is granted for the team's own work. Plandora, its bundled libraries and REA keep their own terms and notices. Consult the [source provenance](legal/PROVENANCE.md), the [REA provenance](legal/REA-PROVENANCE.md) and the [contribution guide](CONTRIBUTING.md) before reusing any content.
