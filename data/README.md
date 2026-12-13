# Working sheets

Your case sheets live here **on your machine only**. Git ignores everything in `data/`
except this README and `templates/`.

Copy the templates:

    cp data/templates/unidentified_template.csv data/unidentified.csv
    cp data/templates/missing_template.csv data/missing.csv

## Columns

| Column | What to enter |
|--------|---------------|
| case_id | NamUs number, e.g. UP12345 or MP67890 |
| sex | male / female / unknown, as NamUs records it |
| race | as NamUs records it, or unknown |
| age_min, age_max | Estimated range (UP) or age when last seen (MP; same number twice) |
| height_min_in, height_max_in | Inches. Convert 5'7" to 67 |
| date_found / date_last_seen | YYYY-MM-DD. YYYY-MM or YYYY if that is all that is listed |
| county / city, state | Two-letter state code |
| lat, lon | Optional. Approximate town or county center only, never an address |
| features | Tattoos, scars, dental work, jewelry, clothing, in plain words, separated by semicolons |
| status | open, or resolved / removed if the NamUs page is gone |
| namus_url | Link to the public case page |
| last_checked | Date you last confirmed the page was live |

Enter only what the NamUs page says. Leave a cell blank if it isn't listed.
