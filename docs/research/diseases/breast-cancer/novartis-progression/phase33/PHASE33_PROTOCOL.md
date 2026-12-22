# Phase 33 Protocol

## Objective
Deep Kaggle Overview/public-doc acquisition, evidence audit vs Phase 29-32, prepare and (if possible) submit documentation-only enquiry via official Vivli/Novartis channel.

## Preflight (EXECUTED)
- Repo `C:\Vijay_GitHub\medicine-research`, branch `main`, start HEAD `be27a8d`.
- Dirty/untracked only: `scripts/run_phase9_ablation.py` preserved.
- Kaggle CLI 2.2.5 still unauthenticated (same error as Phase 32). No credentials changed.

## Acquisition (EXECUTED)
- Attempted Kaggle API: auth required (exit 1).
- Fetched public competition pages via requests (overview/data/rules/evaluation/discussion) — HTTP 200 but JS-rendered shells (~6KB) with no extractable content.
- Public content already verified in Phase 29-32 from Kaggle page snippets/web search; no new endpoint/provenance fields found.

## Submission (BLOCKED)
- Vivli enquiry page (https://search.vivli.org/enquiries/) inspected via browser: requires login/account to submit enquiry. No login created; no form submitted.
- CSDR site had browser TLS cert error; not used for submission. No DUA/DSA/controlled-data request attempted.

## Governance
No credentials printed/changed. No patient-level data. No Kaggle submission. No agreements accepted.
