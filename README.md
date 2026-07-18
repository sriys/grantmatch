# GrantMatch

A Claude-powered tool that helps small nonprofits and small businesses find corporate/foundation funders worth applying to, and drafts a first-pass Letter of Inquiry (LOI) for the strongest matches.

By Sriya Nallaparaju.

## Why I built this

As President of Breaking Barriers in Business RVA, a student-led chapter connecting Richmond-area high schoolers with business and equity mentorship, I've felt the actual bottleneck in nonprofit funding firsthand: it's not that funding doesn't exist, it's that finding the right funders and writing tailored applications takes more time than a volunteer-run org has. Most small nonprofits and small businesses don't have a development team — the person doing outreach is often one person with limited hours.

This tool does the first pass: given an org's profile and a list of candidate funders, it scores fit (High/Medium/Low) with a specific, honest reason for each — including calling out low-fit funders rather than inflating scores just to seem useful — and can draft a tight, funder-specific Letter of Inquiry so a human only has to edit, not start from a blank page.

## What it does

**Match mode:** reads an org profile and a funder list, returns each funder scored for fit with a one-sentence, specific reason.

**Draft mode:** given an org profile and a specific funder, drafts a ~350-word LOI tailored to that funder's stated focus areas — explicitly refusing to invent statistics the org profile doesn't provide, using bracketed placeholders instead.

## Tech stack

- **Claude API** (`anthropic` SDK) for matching and drafting
- CSV for the funder list (easy for a nonprofit volunteer to maintain in a spreadsheet), JSON for the org profile

## Running it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key"
export YOUR_NAME="Your Name"
export YOUR_TITLE="Your Title"

python grantmatch.py --org org_profile.json --funders funders.csv --mode match
python grantmatch.py --org org_profile.json --funders funders.csv --mode draft --funder "Example Community Foundation"
```

`org_profile.json` is modeled on Breaking Barriers in Business RVA (real org, real mission, no private data). `funders.csv` contains fictional example funders — swap in real ones for real use.
