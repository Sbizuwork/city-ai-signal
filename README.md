# City AI Signal

A city dashboard for AI hiring, starting with Minneapolis–St. Paul. Compare hiring employers, AI responsibilities, and skills across weekly snapshots; inspect the source behind each count. No application submission, paid APIs, or public deployment.

## Data model
- **Market:** the Twin Cities metro is the default; Minneapolis proper is a filter. Each role has a named workplace city.
- **Posting:** a stable employer + requisition ID, title, role family, source link, role evidence, AI themes, and skill tags. One posting counts once; themes can overlap.
- **Snapshot:** an ISO Monday week, coverage note, and observed postings. Missing from a later sample does not imply closed.

## Run and refresh
Run in Replit or execute `python3 -m http.server 3000 --directory public` locally. To add a week, copy the snapshot shape in `public/data.json`, check official employer postings, and save with `python3 snapshot.py next-week.json`. The validator rejects duplicate requisitions and non-HTTPS evidence links. Commit the updated history and refresh the preview. No schedule is active.

The Dec 13 starter sample has nine postings, mostly PM roles. These are observed postings, not hires or a claim about the entire market. One sample cannot establish a trend. National remote roles without a listed local site are out of scope.
