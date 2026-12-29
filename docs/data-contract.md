# Data contract and quality notes

## Collection and analysis contract

This is an independent, manually curated public-source sample. It contains no personal applicant records, employee data, employer-internal information or credentials. Source descriptions are short paraphrases; the employer link is the authoritative source when available.

| Field | Meaning |
| --- | --- |
| market | Label of the market being studied |
| snapshots[].week | ISO Monday of the observation week; one point per week |
| snapshots[].observed_on | Date the scan was performed; must be within that week |
| snapshots[].coverage | Source scope, inclusion rules or material coverage changes |
| roles[].id | Stable employer + requisition ID |
| company, title, city, region, family | Employer name, role, employer-listed city, regional grouping and role family |
| evidence, url | Paraphrased AI responsibility and direct HTTPS employer source link |
| themes, skills | Nonempty multi-label lists; each tag counts at most once per role |
| work_mode, closes_on | Optional observed work arrangement and posted application deadline; not promises of current status |

**Deduplication.** The loader rejects repeated IDs (case-insensitively), repeated source URLs and duplicate tags within the same role. A requisition may reappear in a later week; that is a reobservation, not automatically new hiring. The same-week update replaces the prior snapshot. Cross-source aliases or incorrect IDs still require human review.

**Interpretation.** Historical observations are not deleted when a posting closes, and a missing role in a future scan does not establish that someone was hired. For a useful week-to-week comparison, retain the same employer panel and filters, then document any additions, exclusions or source-access failures. A source failure must not be interpreted as zero roles. Employer-listed geography does not determine where a remote employee actually works.

**Technical boundary.** Browser filters use the same JSON for counts, trends and source cards. The dashboard uses text nodes for posting content, HTTPS links, and no external AI API or stored visitor information. Python standard-library validation is non-mutating in `--check` mode; a valid weekly import uses file replacement. The validation only proves structure and counting invariants. It does not independently confirm every posting's content or availability.

## Quality log

The baseline observation date remains December 13, 2026. The following metadata corrections were checked on December 28, 2026; they do not produce a new observation week or change the 40-role count.

- Target's Minneapolis digital eCommerce role: replaced placeholder `target-digital` with `target-r0000482779`, matching [the employer's requisition](https://corporate.target.com/jobs/w27/79/sr-product-manager-digital-ecommerce-emerging-experiences-remote-eligible).
- Optum requisitions [2399100](https://careers.unitedhealthgroup.com/job/eden-prairie/lead-ai-ml-platform-engineer-remote/34088/102860576256) and [2394643](https://careers.unitedhealthgroup.com/job/eden-prairie/senior-ai-ml-engineer-remote/34088/101702682416): clarified the recorded remote arrangement because both job descriptions state that Minneapolis-area hires have a minimum of four days in the office each week.
- Other historical postings were not comprehensively reverified during this maintenance pass. Verify current availability, work arrangements and dates at the original source before acting on a result.

## Product acceptance checks

| Check | Expected |
| --- | --- |
| Statewide baseline | 40 roles, 7 employers, 13 themes |
| Minneapolis proper | 4 roles, 3 employers |
| Minneapolis + Product | 3 roles |
| Minneapolis + Product + Healthcare AI | 0 roles, empty-state explanation |
| All Minnesota + Product + AI platforms | 3 roles |
| Re-import a week | Same number of weeks, latest contents replace earlier contents |
| Add a later comparable week | Chronological additional point, no duplicate-week count |

Run `python3 snapshot.py --check` and `python3 -m unittest discover -s tests -v` to reproduce the data contract checks. The browser checks can be reproduced at the [published dashboard](https://sbizuwork.github.io/city-ai-signal/).
