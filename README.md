# City AI Signal

City AI Signal tracks what Minnesota employers are asking people to build or lead with AI. Start statewide, then narrow to Minneapolis proper, the Twin Cities, Greater Minnesota, or an individual city. Each result links back to the employer and explains why it was included.

[Open the live dashboard](https://sbizuwork.github.io/city-ai-signal/) · No login, install, or API key required.

**Data status:** This is a dated Dec 13, 2026 snapshot, not a live jobs feed. Trend comparisons need more than one comparable observation week.

## Run locally or in Replit

After cloning the repo, run `python3 -m http.server 3000 --directory public` from its root. On that same computer, open `http://localhost:3000`. This address is for local development, not for visitors. To work in Replit, open the [development workspace](https://replit.com/@zedwork11/city-ai-signal) and choose **Run**. GitHub Pages publishes the `public/` folder from `main`.

## What went into the Dec 13 snapshot

- **Sources:** Public employer postings from Target, Optum, Mayo Clinic, Thomson Reuters, Allianz, Mortenson, and Cargill. The statewide pass also looked beyond the metro, including Duluth, St. Cloud, Mankato, and Austin. Only supported postings made the cut. This snapshot is weighted toward the Twin Cities and Rochester, not a statewide census.
- **Inclusion rule:** Include jobs where AI or machine learning is material to what the person will build, govern, research, or help others adopt. A reference to AI in recruiting copy or a generic productivity requirement does not count.
- **Deduplication:** Prefer the employer plus its requisition ID. A posting is counted once even if it appears on multiple boards or carries several theme tags.
- **Geography:** Use an employer-listed Minnesota city. Explicit remote roles are labeled where identified. A Rochester-listed remote role is an employer hiring signal, not proof of an on-site job. National remote roles with no specific Minnesota listing are excluded.

## Refresh a week

Collect source links and short paraphrased evidence for each role. Copy the existing snapshot shape, update the ISO Monday week, observation date, coverage note, and roles. Run `python3 snapshot.py path/to/weekly-snapshot.json`. The same week replaces that week's observation; a new week adds a point to the trend. Commit and refresh Replit. There is no recurring collector running.

Counts are observed postings, not hires or confirmed current vacancies. A role can count toward more than one theme. A jump after expanding the source list is a coverage change, not necessarily demand growth. Keep a consistent source panel before making week-over-week claims.
