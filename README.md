# City AI Signal

**Independent product and market-intelligence project · Minnesota**

Understand what employers are asking people to build or lead with AI, not just how many job descriptions mention it.

[**Open the live dashboard**](https://sbizuwork.github.io/city-ai-signal/) · [Source dataset](public/data.json) · [Data contract & quality log](docs/data-contract.md)

No sign-in, installation, or API key. The demo uses a **Dec 13, 2026 baseline**; it is not a live vacancy feed.

## 60-second case study

**Problem.** Job seekers and local product leaders need evidence of which AI capabilities employers are investing in. A keyword count mixes engineering, product, and generic AI usage; it also obscures whether a role is listed in Minneapolis or elsewhere in the metro.

**Product decision.** Build a lightweight, evidence-first dashboard rather than a scraper or job board. Use one record per employer requisition, allow multiple AI themes per role, and keep geography separate from role family. Start with the broader employer-listed Minnesota sample and let a reader narrow to Minneapolis proper or product roles. Show the denominator and link directly to the source evidence.

**What the baseline shows.** These are counts from the one stored observation week beginning Dec 7, 2026, not estimates of statewide demand.

| Observed signal | Count |
| --- | ---: |
| Unique postings / employers | 40 / 7 |
| Twin Cities metro / Minneapolis proper | 32 / 4 |
| Product-role postings statewide | 7 |
| AI platforms (all role families) | 13 |
| AI platforms (Product roles) | 3 |
| AI agents (all role families) | 11 |

**How it changes a decision.** A reader targeting technical AI product roles would see 7 product postings in the sample, three tagged with AI platforms. That supports investigating platform and integration skills as one lead, not claiming that platforms dominate the entire market. A Minneapolis-only lens returns just four total postings (three product roles); treating suburban postings as Minneapolis would conceal that distinction. Target, Optum and Mayo Clinic contribute 35 of the 40 observations. Their concentration makes a fixed, broader employer panel more valuable than an artificial trend line.

**Trade-offs.** Manual review and direct source links invite verification but limit breadth and freshness. Multi-label themes preserve nuance, so their counts need not sum to 40. Static data makes the first release easy to open and cheap to run, but there is no automated collection. A remote-eligible job listed in Rochester or Eden Prairie is an employer signal, not proof of an on-site local vacancy.

**Next decision.** Before interpreting week-over-week movement, collect another observation using the same source panel and inclusion rules; log coverage changes separately. Decide whether platform work deserves a dedicated view after testing filter usability with job seekers. Proposed success measures: time to find three relevant leads; percentage of records with a verifiable employer requisition and evidence; and comparable source coverage across weeks. These are future validation measures, not achieved user-impact metrics.

## Try it in one minute

1. Open the [live dashboard](https://sbizuwork.github.io/city-ai-signal/). On the Dec 7 snapshot, expect **40 postings, 7 employers and 13 themes**.
2. Select **Minneapolis proper**: 4 postings, across 3 employers.
3. Keep Minneapolis selected and choose **Product**: 3 postings.
4. Add **Healthcare AI** as the theme: 0 postings, with a clear empty state. This is a result for the chosen sample, not evidence of no demand.
5. Reset area and theme, keep Product, then select **AI platforms**: 3 postings. Open a source to understand why it was included.

Weekly observations remain explicitly baseline-only until a second week is collected.

## Run and verify locally

After cloning the repository, run:

```sh
python3 snapshot.py --check
python3 -m unittest discover -s tests -v
```

**Verification performed Dec 28, 2026:** The current baseline passed validation (1 snapshot, 40 postings). All 13 standard-library contract tests passed, covering identity/source deduplication, tag uniqueness, observation-date validity, source-link safety, evidence, regional labels, baseline counts, and same-week versus new-week behavior. The tests validate structure and counts, not whether each posting is still accepting applications.

To develop locally, run `python3 -m http.server 3000 --directory public` from the repo root. Open `http://localhost:3000` on the same computer, or choose **Run** in the [Replit development workspace](https://replit.com/@zedwork11/city-ai-signal). External visitors should use the GitHub Pages link above; they do not need to run a local server.

## Method and refresh process

- **Sources:** Public employer postings from Target, Optum, Mayo Clinic, Thomson Reuters, Allianz, Mortenson and Cargill. The original statewide pass also looked beyond the metro, including Duluth, St. Cloud, Mankato and Austin. This is a selective sample, weighted toward the Twin Cities and Rochester.
- **Inclusion:** AI or ML must be material to what the person will build, govern, research or help others adopt. Generic productivity requirements do not count.
- **Identity:** Use employer plus requisition ID. A role counts once per observation week, even if it appears on another board or has several theme tags.
- **Location:** Use the employer-listed Minnesota city and distinguish remote eligibility from confirmed geography of work. National remote jobs without a Minnesota listing are excluded.

See the [data contract](docs/data-contract.md) for the schema, limitations, and correction log. To refresh, collect source links and brief evidence, copy the existing snapshot shape, and enter the Monday week plus actual observation date and source coverage note. Run:

```sh
python3 snapshot.py path/to/weekly-snapshot.json
python3 snapshot.py --check
python3 -m unittest discover -s tests -v
```

The same week replaces that week's observation; a new week adds a point. Commit the validated dataset. GitHub Pages publishes the static `public/` folder from `main`; there is no recurring collector or inference API running.

Counts describe observed postings, not hires, job creation, or confirmed current vacancies. A jump caused by an expanded source list is a coverage change, not necessarily demand growth.
