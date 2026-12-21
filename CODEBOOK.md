# Codebook

Use this guide to reproduce a coding decision, find the original wording, or explain a disagreement. The public workbooks and CSVs use the same identifiers.

## Provisions: what does the passage support?

- **Find it:** `working_id` identifies the coding record. Follow `source_id` to its document and `exact_locator` to the passage.
- **Read its scope:** Use `jurisdiction`, `regulatory_layer`, `legal_force`, `ai_use`, and `measure_or_instrument` to distinguish where the passage applies, what it governs, and whether it binds anyone. Separate general data-protection baselines from rules for a specific healthcare use.
- **Identify who can do what:** Read `regulated_actor`, `trigger`, `institutional_duty`, `affected_party`, `patient_option`, `practical_channel`, and `exceptions_and_limits` together. An institutional obligation is not automatically a patient right.
- **Keep the wording traceable:** `local_term` preserves original terminology. `working_translation` is a research aid, not an authoritative translation. The `comparison_group` and `comparability_note` say what can and cannot be compared.
- **Check the evidence:** `evidence_status` describes support for the entry. `review_status` records whether the coding has been checked independently. `search_id` records the route to evidence.

## Sources: which version did we read?

`source_id` identifies an official document record. Read `issuing_jurisdiction`, `governing_level`, and `applies_in` separately. `authority`, `official_title`, `title_en`, and `source_language` help you find and identify it. `instrument_type`, `binding_force`, `version_locator`, and `instrument_status` distinguish proposals, binding instruments, and guidance. `effective_date` and `applicability_date` can differ; use `checked_on`, `official_url`, and `status_source_url` to reproduce the check. Record dates in ISO format when known; do not guess.

## Search Log: where did we look?

Match `search_id` to find the `jurisdiction`, `workflow`, `question`, `official_corpus`, `query_or_route`, `checked_on`, `search_result`, and `scope_limit`. An empty cell does not settle the question.

- **Not mentioned in this source:** A relevant version was read and did not address the question.
- **Not yet verified:** A source, passage, or status still needs checking.
- **Not applicable:** The question falls outside the passage’s scope; document why.

Record uncertainties rather than filling them by inference. A second reader should check the locator, scope, status, and rationale before a provisional entry becomes verified.
