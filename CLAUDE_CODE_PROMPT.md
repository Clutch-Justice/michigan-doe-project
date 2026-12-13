# Claude Code Prompt: Michigan Doe Project, Phase 0 and 1

Paste everything below the line into Claude Code, opened in your local `michigan-doe-project` folder.

---

You're helping me run the Michigan Doe Project, a Clutch Justice open research project. It
compares Michigan unidentified person (UP) cases with missing person (MP) cases nationwide,
using information from NamUs public case pages, and ranks pairs for a human to review.
Read README.md, ETHICS.md and docs/METHODOLOGY.md before doing anything.

Hard rules, no exceptions:
- Never commit or push anything in data/ except data/README.md and data/templates/.
  Run `git status` before every commit and stop if a case sheet shows up.
- Never fetch, scrape or automate requests to NamUs or any other site. I enter case
  information by hand from NamUs's public pages. You work only on files already in this folder.
- Never describe a pair as an identification or a match. Call them "candidate pairs."
- Never put real case data in tests, commits, commit messages or docs. Synthetic only.
- Keep this run small. Tell me before any step that will take more than a few minutes,
  and stop if something isn't working instead of retrying in a loop.

Phase 0: Setup check
1. Confirm the folder structure matches the README and that .gitignore covers data/.
2. Run `python3 -m pytest tests/` and report the result.
3. Check data/unidentified.csv and data/missing.csv exist. If not, copy them from
   data/templates/ and stop so I can fill them in.

Phase 1: Clean and validate my working sheets
1. Validate both sheets against data/README.md: required columns, YYYY-MM-DD dates (or
   YYYY-MM / YYYY), heights in inches, two-letter state codes, sex values.
2. Write a validation report to data/output/validation.txt listing every row with a problem
   and what's wrong. Do not "fix" values by guessing; flag them for me.
3. Flag any row where last_checked is more than 30 days old so I can re-check the NamUs page.

Phase 2: Score
1. Run `python3 src/score_matches.py --top 10 --min-score 40`.
2. Summarize: number of UP cases, MP cases, pairs excluded by each rule, candidate pairs kept.
3. Write data/output/review_sheet.csv: for each candidate pair, the two case ids, score,
   shared_terms, the two namus_url values, and blank columns for `reviewer_notes`,
   `details_that_fit`, `details_that_dont`, `still_live_checked_on`, `decision`
   (submit / drop / need more info).
4. Show me the top 10 pairs in a table. No commentary on whether they are the same person.

Phase 3 (only if I ask): Method improvements
Suggest up to three improvements to the scoring, each with a synthetic test. Implement only
the ones I approve, updating docs/METHODOLOGY.md in the same commit.

When done, remind me: candidate pairs that hold up after my review go to
https://clutch-intel.lovable.app/tip, never anywhere public.
