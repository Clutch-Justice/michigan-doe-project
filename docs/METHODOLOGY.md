# Methodology

The scorer ranks pairs of one unidentified person (UP) and one missing person (MP). It is a
triage tool. It decides which two files a human should read next.

## Stage 1: Hard exclusions

A pair is dropped if any of these is true:

| Rule | Why |
|------|-----|
| Recorded sexes differ (both known) | Cannot be the same person |
| Date found is before date last seen | The person was found before they went missing |
| Age ranges cannot overlap, after adding years elapsed | Too young or too old |
| Height ranges cannot overlap, with a 2-inch tolerance | Body size doesn't fit |
| Either case is flagged `resolved` or `removed` | No longer an open public case |

"Unknown" never excludes. Missing information keeps a pair in and simply scores lower.

Age check: the MP's age when last seen, plus the years between last seen and date found,
must fall inside the UP's estimated age range, widened by 3 years on each side.

## Stage 2: Scoring (0 to 100)

| Component | Max | How |
|-----------|-----|-----|
| Time gap | 20 | Full points if found within 1 year of last seen; declines over 30 years |
| Distance | 20 | Full points under 50 miles; declines to 0 at 1,500 miles. If no coordinates, same state = 10, Michigan-adjacent state = 6 |
| Age fit | 15 | How centered the MP's projected age is in the UP range |
| Height fit | 10 | Overlap of height ranges |
| Race/ancestry | 5 | Match on recorded category; unknown = 2 |
| Distinguishing features | 30 | Shared specific terms (tattoo words, scar locations, dental work, jewelry, clothing). Specific shared terms weigh more than common ones |

Features are compared as lowercase keyword sets from the `features` column. A small stopword
list removes generic words. Terms like "tattoo", "scar", "left thigh", "gold crown" or a named
design score higher because they are rarer across the working sheet (inverse frequency).

## Stage 3: Human review

The top of the list is read by a person, against the live NamUs pages. The reviewer writes
down what lines up and what doesn't. Only pairs that hold up go to the tip portal.

## Known limits

- The scorer only knows what contributors typed in. Garbage in, garbage out.
- Descriptions written decades apart use different words for the same thing.
- Some UP age and height ranges are very wide; those pairs will crowd the middle of the list.
- No score replaces dental, fingerprint or DNA comparison.

## Changing the method

Open a pull request that changes `src/score_matches.py` and this file together, with a test
in `tests/`. Use the synthetic fixtures only. Never use real case data in tests.
