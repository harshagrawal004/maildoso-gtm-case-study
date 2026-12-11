#!/bin/sh
# Re-runs the whole pipeline from the inputs in data/. Free: plain HTTP and public job-board feeds, no API keys.
# data/size_hq.csv and data/size_linkedin.csv come from data-provider searches and are kept as inputs.
set -e
cd "$(dirname "$0")/.."
python3 scripts/fit_check.py data/candidates.csv data/fit_check.csv     # stage built for re-runs: SOC 2 Type II fit check
python3 scripts/job_signals.py data/candidates.csv data/job_signals.csv # open jobs naming security review work
python3 scripts/build_accounts.py                                       # rules in order, scoring, Target_Accounts
python3 scripts/build_contacts.py                                       # Target_Contacts for the top five
python3 scripts/export_evidence.py                                      # page text behind every quote
