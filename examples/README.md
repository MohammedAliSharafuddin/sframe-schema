# Example .sframe objects

Both files here are **synthetic**: the layer content strings (e.g.
`"instrument-content-example"`) are placeholder literals, not real instrument
payloads, and the hashes are genuinely computed SHA-256 chains over those
placeholder strings (not fabricated hex). They exist to exercise the schema
and the reference validator, not to represent a real study.

- `aic_rsam_stage_5_complete.json` — all five layers present and chained,
  `lifecycle_stage: "5/5"`. Validates cleanly and reports full chain linkage.
- `aic_rsam_stage_2_draft.json` — only `instrument` and `version` present,
  no `bibliographic` block. Still schema-valid (a partial chain is not an
  invalid object), lifecycle stage `2/5`, not citable yet.

Regenerate or extend these with `python3 -c` / any SHA-256 tool following the
chain algorithm in `spec.Rmd` Section 2: `hash = SHA256(content + previous_hash)`.

No implementation writes the five-layer `full` profile yet, so these files
stay illustrations until one does.

## Instrument profile (added 2026-08-22, 0.4.3 files added 2026-12-07, 0.4.4 files added 2026-12-16 and 2026-12-23, 0.5 file added 2026-12-23)

| File | What it is |
|---|---|
| `instrument_profile_surveyframe_040.sframe` | Real output from surveyframe 0.4.0's `write_sframe()`. Validates against the `instrument` profile. Not synthetic. |
| `instrument_profile_surveyframe_040_responses.csv` | The matching response data, 80 rows. |
| `instrument_profile_surveyframe_043.sframe` | Real output from surveyframe 0.4.3's `write_sframe()` (the package's `first_survey` demo), with the 0.4.3 fields: `study`, plan blocks linked to objectives, and the RFC 8785 hash. Validates against the `instrument` profile. Not synthetic. |
| `instrument_profile_surveyframe_044.sframe` | Real output from the surveyframe 0.4.4 development version's `write_sframe()`: the `first_survey` demo with 2 author entries carrying `credit_roles` (v0.4-draft), one of them a single role written as a 1-element array. The first author is ORCID's public test record. Validates against the `instrument` profile. Responses as for the 0.4.3 file. |
| `instrument_profile_surveyframe_044_matrix.sframe` | Real output from the surveyframe 0.4.4 development version's `write_sframe()`: the `matrix_likert` demo with `render.matrix_style` set to `compact` and a scale over 3 matrix rows. The demo itself carries `row_labels`. Validates against the `instrument` profile. |
| `instrument_profile_surveyframe_05.sframe` | Output from the unreleased surveyframe 0.5 development version's `write_sframe()`: the `sem_pls` demo with a 4th model, `m4`, whose construct `experience` is measured by 2 other constructs. Validates against the `instrument` profile. To be written again when 0.5 is released. |
| `instrument_profile_surveyframe_043_responses.csv` | The matching response data, 55 rows. The 2 display items (`section_break`, `text_block`) collect no answer and have no column. |

A `.sframe` carries the instrument only, never the responses. The two files
join on column id: every `items[].id` in the instrument is a column in the
CSV. This pairing is the shape a consuming application reads.

The other examples in this directory are hand-written illustrations of the
`full` five-layer profile, which no implementation emits yet.

## Study bundle (added 2026-12-23, for the unreleased surveyframe 0.6)

`study_bundle_surveyframe_06/` is a folder written by the surveyframe 0.6
development version's `sframe_bundle()` from the package's `two_group` demo,
to be written again when 0.6 is released.

| File | What it is |
|---|---|
| `bundle.json` | The manifest, signed with a key made for this example and not kept |
| `instrument.sframe`, `responses.csv`, `results.json` | The demo, its responses and the results record of its plan |
| `extras/review.json`, `extras/pilot.json` | A review and a pilot record |
| `ai_log.json` | An AI-disclosure ledger with 1 entry |

The review, the pilot and the ledger entry are **invented** to show the
format. No review, pilot or translation took place, and `Example model 1` is
no real tool. The hashes and the signature are genuine.

Check the folder with
`python3 validator/validate_sframe.py examples/study_bundle_surveyframe_06/bundle.json`.
The files must keep their exact bytes, so `.gitattributes` stops git from
changing their line endings.
