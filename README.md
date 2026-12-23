# sframe-schema

**Status: `v0.6-draft`, not stable. Do not treat as a frozen standard.**

## Conformance profiles (added 2026-08-22)

The schema defines two profiles. A file is valid if it conforms to either.

| Profile | Schema | What it is | Status |
|---|---|---|---|
| `instrument` | `schema/sframe-instrument.schema.json` | Layer 1 plus the verification hash, serialised flat. What surveyframe's `write_sframe()` emits. | **implemented, CRAN 0.4.0, extended for 0.4.3 and 0.4.4, with the 1 field 0.5 adds** |
| `full` | `schema/sframe.schema.json` | The complete five-layer provenance chain. | target, written by no implementation yet |

The validator detects the profile from the object's own shape and reports
which one it checked.

This split exists because the two were previously out of step: the reference
validator passed this repository's hand-written examples and **rejected every
real file the reference implementation produced**, on `sframe_schema_version`,
`layers` and `meta.author`. The five-layer model is the target and is not
being abandoned. The instrument profile records what is actually shipping, so
a consumer can implement against something real today.

surveyframe 0.6, which is not released, adds a study bundle around the
`.sframe` file. A bundle is not an `.sframe` file and conforms to neither
profile. Its files have schemas of their own, listed under Repository
contents and described in spec Section 2.1.

Files carry `sframe_format` to say which shape they are. Files written before
2026-08-22 have no such field and conform to neither profile; they are
readable by surveyframe but predate format versioning.

A standalone, independently versioned JSON Schema for the `.sframe` object
defined by the [surveyframe](https://CRAN.R-project.org/package=surveyframe) R
package, plus the Derivative Citation Model that gives `.sframe` instruments a
citable, hash-based identity without issuing them individual DOIs.

This repository is decoupled from surveyframe's own release cycle on purpose:
the schema should be usable by tooling in any language, not only R, and its
version number should track schema stability, not package features.

### Checked against surveyframe 0.4.3 on CRAN, 2026-12-07

surveyframe 0.4.3 was published on CRAN on 7 December 2026. The `.sframe`
files its 28 demos write all validate against the `instrument` profile, and
every top-level field they carry is described here. `examples/` gains a real
0.4.3 file and its responses. The schema text is otherwise unchanged from the
2026-11-14 entry below.

### Study bundle schemas, 2026-12-23 (v0.6-draft)

- 4 schemas added for the JSON files surveyframe 0.6 writes: the study
  bundle's manifest (`bundle.json`), its AI-disclosure ledger (`ai_log.json`)
  and the review and pilot records.
- The `.sframe` format is unchanged in 0.6 and so is the `instrument`
  profile.
- The bundle is separate from the `full` profile, which stays as it was. The
  2 have other component names and other chains, so neither validates as the
  other.
- The validator reads the 4 new files. For a `bundle.json` it also recomputes
  the chain and hashes the files beside it.
- surveyframe 0.6 is not released. These schemas were checked against its
  development version and can change before its release. `results.json`, the
  results record that a bundle can hold, has no schema here, since its
  contents differ by analysis method.

### Instrument profile changes, 2026-12-23 (v0.5-draft)

- A construct in `models[].measurement.constructs` may carry `constructs`,
  optional: the ids of 2 or more constructs of the same model that measure
  it, which makes it a higher-order construct.
- The field comes from surveyframe 0.5, which is not released. It can change
  before that release, and this entry will be checked again then.
- No field became required, and every file valid under v0.4-draft stays
  valid unless it already carried a `constructs` of another shape, which no
  released surveyframe writes.

### Instrument profile changes, 2026-12-23 (v0.4-draft)

- `items[].row_labels` added, optional: the text shown for a matrix row,
  keyed by the row as `matrix_items` names it. The row's name still makes
  the response column, so language versions of 1 instrument store the same
  columns.
- `matrix_style` added, optional, on an item and in `render`: `standard` or
  `compact`, the layout a survey page draws a matrix in. An item's own value
  comes before the one in `render`.
- `scales[].items` says that a scale may list a matrix row by its response
  column, `<item id>__<row>`.
- surveyframe 0.4.4, in development on this date, writes all 3. v0.3-draft
  accepted them only because an item, a scale and `render` take extra keys.
- The profile descriptions no longer say that layers 3 to 5 arrive with
  surveyframe 0.6. No implementation writes the `full` profile.
- No field became required. A file whose `row_labels` or `matrix_style` has
  another shape now fails, and surveyframe 0.4.4 refuses to read one. Every
  `.sframe` file tracked in surveyframe 0.4.3 and 0.4.4 validates as before.

### Instrument profile changes, 2026-12-16 (v0.4-draft)

- An author entry in `meta.authors` may carry `credit_roles`, optional: an
  array of CRediT role ids (Contributor Roles Taxonomy, ANSI/NISO
  Z39.104-2022), each once, from `conceptualization`, `data_curation`,
  `formal_analysis`, `funding_acquisition`, `investigation`, `methodology`,
  `project_administration`, `resources`, `software`, `supervision`,
  `validation`, `visualization`, `writing_original_draft` and
  `writing_review_editing`. Inside the hash, as the rest of `meta` is.
  surveyframe 0.4.4 writes it.
- No field became required, and no file valid under v0.3-draft fails.

### Instrument profile changes, 2026-11-14 (v0.3-draft)

- `hash` describes the hash surveyframe 0.4.3 writes: SHA-256 over the file
  with `hash.value` empty, in RFC 8785, the JSON Canonicalization Scheme.
  The old text said only that keys sort alphabetically.
- `hash.canonical` added, optional, and only `"rfc8785"` is allowed. It names
  the canonical form, sits inside the hash, and is absent from files written
  before 0.4.3, which keep their older forms and still conform.
- The `amendments` content hashes are taken in the same form as `hash`.
- `study.preregistration` added, optional: `exclusion_rules`, `stopping_rule`,
  `primary_outcomes`, `secondary_outcomes`, `multiplicity` and
  `contingency`, each a non-blank text, any of them absent, and no other
  key. Inside the hash, as the rest of the study is.
- No field became required. All 34 `.sframe` files tracked in surveyframe and
  this repository's example stay valid, except the 2 surveyframe test
  fixtures written to carry an unknown `canonical`, which the package refuses
  too.

### Instrument profile changes, 2026-11-04 (v0.3-draft)

- `study` added, for surveyframe 0.4.3: the problem statement, the
  objectives with ids, and the sampling plan (population, method from a
  fixed list, `method_other` for an `other` method, planned n). Never shown
  to respondents, and inside the hash.
- Plan blocks gain `objective`, the id of the objective a block serves, and
  the `hypotheses` shape is documented: a text `null`, a text `alternative`
  or both, or `null`.
- `references[].cited_by` gains 2 targets: `hypothesis:<block id>`, the
  hypotheses a plan block declares, and `study`.
- No field became required. All 26 `.sframe` files tracked in surveyframe and
  this repository's example stay valid. `analysis_plan` entries must now be
  objects, so a draft-era file with free-text plan entries fails (see the
  version policy in spec Section 6).

### Instrument profile changes, 2026-10-01

- `references` added, for surveyframe 0.4.3: the works an instrument cites,
  as CSL-JSON records, each with optional `cited_by` targets naming the
  item, scale, plan block or model that cites it. Optional, and present only
  when non-empty, so earlier files are unaffected.
- `designs` and `amendments` documented. surveyframe has written both since
  0.4.0, and the profile accepted them only because it does not forbid
  extra keys, so a consumer had no description of either.
- No field became required, so every file valid before is valid now.

## Why hash-based identity, not DOIs

An `.sframe` instrument is never assigned its own DOI. Its identity is a
chained SHA-256 manifest hash covering five lifecycle layers (instrument,
version/pre-registration, response, analysis and reporting, and a verification
manifest). The manifest hash is a hash chain: each layer's hash depends on the
content and hash of the layer before it, so changing any layer, or their
order, breaks every hash after it. The chain shows that the layers are as they
were when last sealed. It does not show when they were sealed: anyone with the
file can edit it and seal it again. A time-stamped deposit of the hash before
data collection, such as an OSF registration, is what shows precedence. Citations generated from an `.sframe` object carry that hash,
not a DOI; the only DOI in any generated citation belongs to the parent
surveyframe package. See `spec.Rmd` for the full field-by-field specification
and the chain algorithm.

## Repository contents

| Path | Purpose |
|---|---|
| `schema/sframe.schema.json` | The JSON Schema, `full` profile, `v0.1-draft` |
| `schema/sframe-instrument.schema.json` | The JSON Schema, `instrument` profile, matches surveyframe 0.4.4 and the 0.5 development version |
| `schema/sframe-bundle.schema.json` | The JSON Schema of a study bundle's `bundle.json`, for the unreleased surveyframe 0.6 |
| `schema/sframe-ai-log.schema.json` | The JSON Schema of a bundle's `ai_log.json`, for the unreleased surveyframe 0.6 |
| `schema/sframe-review.schema.json`, `schema/sframe-pilot.schema.json` | The JSON Schemas of the review and pilot records, for the unreleased surveyframe 0.6 |
| `spec.Rmd` | Formal specification: fields, validation rules, chain algorithm, DDI/CodeMeta/PROV-O mappings |
| `validator/validate_sframe.py` | Reference validator in Python (no R dependency) |
| `examples/` | Example `.sframe`-shaped JSON at each lifecycle stage |
| `CITATION.cff` | This repository's own citation metadata |

## Relationship to surveyframe

surveyframe validates instruments against this schema; this schema does not
depend on surveyframe. The schema will not be declared stable (1.0) until an
implementation writes the chain it documents and the schema has been
validated against that real output.

## Related work

The five-layer chained provenance framework this schema documents is
described in Sharafuddin (2026), *Social Science Research 6.0: A
Proof-of-Integrity Framework for Tamper-Evident Survey Instruments Using an
Open-Source R Package*, SocArXiv preprint:
[10.31235/osf.io/jmbv8_v1](https://doi.org/10.31235/osf.io/jmbv8_v1).

## Licence

CC BY 4.0 for the specification and schema. See `LICENSE`.
