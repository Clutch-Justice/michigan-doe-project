# Michigan Doe Project

An open research project from [Clutch Justice](https://clutchjustice.com) that compares
unidentified person cases found in Michigan with missing person cases nationwide, using
the public information in [NamUs](https://namus.nij.ojp.gov), and sends possible matches
to the people who can test them.

Launch article: https://clutchjustice.com/2026/12/15/michigan-doe-project/

## What this repo is

- **The method** (`docs/METHODOLOGY.md`): how pairs of cases are screened and scored.
- **The code** (`src/score_matches.py`): a scoring tool that reads your own local working
  sheets and ranks candidate pairs for a human to read.
- **The rules** (`ETHICS.md`): what contributors do and never do with a possible match.

## What this repo is NOT

- It is **not** a copy of NamUs. No case data is committed here, ever.
- It does **not** identify anyone. A score is a reason to read two files, nothing more.
- It is **not** a place to post leads. Possible matches never go in issues, pull requests,
  discussions, commits or social media.

## How it works

1. You look up cases on NamUs's public site and record the basics in a local working sheet
   (`data/unidentified.csv` and `data/missing.csv`). Templates are in `data/templates/`.
   Your `data/` files stay on your machine; `.gitignore` keeps them out of the repo.
2. You run the scorer. It rules out impossible pairs (wrong sex, found before missing,
   ages or heights that cannot overlap) and ranks the rest.
3. You read the top pairs against the live NamUs pages, carefully.
4. If a pair still holds up, you submit it through the
   [Clutch Intel tip portal](https://clutch-intel.lovable.app/tip). Clutch Justice reviews it
   and sends credible leads to the investigating agency or NamUs.

## Quick start

```bash
python3 -m pip install -r requirements.txt
cp data/templates/unidentified_template.csv data/unidentified.csv
cp data/templates/missing_template.csv data/missing.csv
# fill in your working sheets from NamUs public pages
python3 src/score_matches.py --top 25
python3 -m pytest tests/
```

Output goes to `data/output/candidates.csv` (also ignored by git).

## Contributing

Read `ETHICS.md` first, then `CONTRIBUTING.md`. Improvements to the method, the tests and the
documentation are welcome through pull requests. Leads are not.

## Credit

Case information comes from NamUs, the National Missing and Unidentified Persons System,
funded by the National Institute of Justice, U.S. Department of Justice. This project is
independent and is not endorsed by NamUs, NIJ or the Department of Justice.

## License

Code: MIT (see `LICENSE`). Documentation: CC BY 4.0.
