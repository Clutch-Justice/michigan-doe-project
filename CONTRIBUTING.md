# Contributing

Thanks for helping. Read `ETHICS.md` before anything else.

## Ways to help

- **Case review:** build a working sheet from NamUs public pages and read the top pairs.
- **Method:** improve scoring, feature matching, or distance handling in `src/`.
- **Tests:** add synthetic test cases in `tests/`.
- **Docs:** make the setup clearer for people who don't code.
- **Specialists:** forensic odontology, anthropology and medicolegal folks, please help tune how
  physical details are weighted. Open an issue using the "Method improvement" template.

## Pull requests

- One change per pull request.
- If you change scoring, update `docs/METHODOLOGY.md` in the same pull request.
- Tests must pass: `python3 -m pytest tests/`
- Synthetic data only. Any pull request containing real case data is closed and the commit
  history is cleaned.

## Issues

Use issues for bugs, method ideas and documentation. **Do not use issues for leads.** Leads go
to https://clutch-intel.lovable.app/tip only.

## Code of conduct

Be kind, be careful, and remember who these files are about.
