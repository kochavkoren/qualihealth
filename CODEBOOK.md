# Codebook

## Units

One row in Sources describes one version of an official document. One row in Provisions describes one coded passage in that version. Each provision points to a stable source ID and a precise locator.

## Sources

- source_id: stable text identifier, such as S-001.
- jurisdiction, level: the place and governing layer; distinguish federal, state, district, national and supranational.
- authority, title, source_kind: issuing body, official title, and instrument type (bill, statute, regulation, guidance, or other).
- legal_status: proposed, enacted not yet effective, in force, superseded, withdrawn, nonbinding, or not verified. Record status for the version checked; check partial effective dates at passage level.
- version, published_on, effective_on, checked_on, official_url: dates use YYYY-MM-DD when known. Do not guess dates.

## Provisions

- provision_id, source_id, locator: unique ID, matching source, and section, paragraph or page.
- layer: data-protection baseline or use-specific healthcare AI rule. Classify at passage level.
- ai_use, actor, action, conditions, exception: describe the use and who does what, under which conditions. Paraphrase rather than broaden the source.
- search_question, finding, confidence_note: record the question, what the cited passage supports, and any uncertainty. Code “not mentioned in this source” only after checking a relevant version; “not yet verified” if review is outstanding; “not applicable” only with scope reasoning. Do not infer compliance or absence of law.

Unknown metadata stays blank with an explanation where it affects interpretation. A second reader should check the locator, scope, status, and rationale before a provisional entry becomes verified.
