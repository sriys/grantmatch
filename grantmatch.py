"""
GrantMatch
==========
A Claude-powered tool that helps small nonprofits and small businesses find
corporate and foundation funders worth applying to, and drafts a first-pass
Letter of Inquiry (LOI) for the strongest matches.

Most small orgs don't have a development team. The person doing outreach is
often a volunteer or a one-person show, and the actual bottleneck is time:
reading dozens of funder guidelines to find the handful worth a real
application. This tool does the first-pass filtering and drafting so a human
can spend their limited time on the highest-value applications, not on
reading every funder's website.

Usage:
  python grantmatch.py --org org_profile.json --funders funders.csv --mode match
  python grantmatch.py --org org_profile.json --funders funders.csv --mode draft --funder "Example Community Foundation"
"""

import os
import csv
import json
import argparse
from pathlib import Path

from anthropic import Anthropic

CONFIG = {
    "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY", ""),
    "your_name": os.getenv("YOUR_NAME", "Your Name"),
    "your_title": os.getenv("YOUR_TITLE", "Volunteer / Development Lead"),
}


def load_org(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_funders(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_match_prompt(org: dict, funders: list[dict]) -> str:
    return f"""You are helping a small nonprofit prioritize which funders to
apply to, given limited staff time.

ORGANIZATION PROFILE:
{json.dumps(org, indent=2)}

CANDIDATE FUNDERS:
{json.dumps(funders, indent=2)}

For each funder, output:
- Fit score: High / Medium / Low
- One sentence why (be specific — cite the actual overlap or mismatch between the org's mission and the funder's stated focus areas)

Sort the list High to Low. Be honest about Low-fit funders rather than
inflating scores — the whole point is to save time by ruling things out."""


def build_draft_prompt(org: dict, funder: dict) -> str:
    return f"""Draft a Letter of Inquiry (LOI) — NOT a full grant application —
from the organization below to the funder below. LOIs are typically 1 page,
300-400 words, and their only job is to earn an invitation to submit a full
proposal.

ORGANIZATION:
{json.dumps(org, indent=2)}

FUNDER:
{json.dumps(funder, indent=2)}

Signed by: {CONFIG['your_name']}, {CONFIG['your_title']}

Structure:
1. Opening: who we are, one sentence, specific (no "we are a nonprofit dedicated to...")
2. The need: what problem we address, with a concrete detail or number if the org profile provides one
3. What we're asking for: program/amount, tied explicitly to something in the funder's stated focus areas
4. Close: brief, confident, no groveling

Do not invent statistics not present in the org profile. If the org profile
lacks a number the letter would benefit from, leave a bracketed placeholder
like [INSERT: number of families served] rather than making one up."""


def run_match(org_path: str, funders_path: str):
    client = Anthropic(api_key=CONFIG["anthropic_api_key"])
    org = load_org(org_path)
    funders = load_funders(funders_path)
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=800,
        messages=[{"role": "user", "content": build_match_prompt(org, funders)}],
    )
    print(response.content[0].text.strip())


def run_draft(org_path: str, funders_path: str, funder_name: str):
    client = Anthropic(api_key=CONFIG["anthropic_api_key"])
    org = load_org(org_path)
    funders = load_funders(funders_path)
    funder = next((f for f in funders if f["name"].lower() == funder_name.lower()), None)
    if not funder:
        raise SystemExit(f"Funder '{funder_name}' not found in {funders_path}")
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=700,
        messages=[{"role": "user", "content": build_draft_prompt(org, funder)}],
    )
    print(response.content[0].text.strip())


def main():
    if not CONFIG["anthropic_api_key"]:
        raise SystemExit("Set ANTHROPIC_API_KEY before running.")

    parser = argparse.ArgumentParser(description="GrantMatch — funder matching + LOI drafting for small orgs")
    parser.add_argument("--org", default="org_profile.json")
    parser.add_argument("--funders", default="funders.csv")
    parser.add_argument("--mode", choices=["match", "draft"], default="match")
    parser.add_argument("--funder", help="Funder name, required for --mode draft")
    args = parser.parse_args()

    if args.mode == "match":
        run_match(args.org, args.funders)
    else:
        if not args.funder:
            raise SystemExit("--funder is required for --mode draft")
        run_draft(args.org, args.funders, args.funder)


if __name__ == "__main__":
    main()
