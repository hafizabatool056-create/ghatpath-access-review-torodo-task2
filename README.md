# Task 1: Quarterly User Access Review

Access review for Ghatpath Coach Lines (fictional, synthetic data). Review date: 30 November 2026.

| File | What it is |
| --- | --- |
| [TASK2-SUMMARY.md](TASK2-SUMMARY.md) | Short table of leaver and contractor accounts, with the message to IT |
| [findings.csv](findings.csv) | All 48 findings |
| [identity_map.csv](identity_map.csv) | All 261 accounts matched to people |
| [ESCALATION.md](ESCALATION.md) | Post-exit activity memo |
| [ACCESS-REVIEW-REPORT.md](ACCESS-REVIEW-REPORT.md) | Review report |
| [review.py](review.py) | The script that produces findings.csv and identity_map.csv |

The kit's `hr/`, `exports/`, `policy/`, `templates/` and `tools/` folders are included unchanged. The kit's original instructions are in [KIT-README.md](KIT-README.md).

## How to repeat

Needs Python 3.9 or newer, standard library only. From this folder:

```
python review.py
python tools/check_findings.py findings.csv
```

## Checker output

```
PASS  file is UTF-8
PASS  header is exactly: finding_id,finding_type,rule_ref,system,account,person_id,evidence,severity,action
PASS  file has finding rows (48)
PASS  every row has 9 columns
PASS  every finding_id looks like F-001
PASS  finding_id values are unique
PASS  finding_type is one of the 9 codes
PASS  rule_ref matches the finding_type
PASS  severity matches the finding_type
PASS  system is one of the allowed names
PASS  SOD-4 rows use system booking_console+finance
PASS  every account exists in the export of that system (exact spelling)
PASS  every person_id exists in hr_roster.csv or contractors.csv
PASS  person_id is filled in where the policy needs it
PASS  no duplicate findings for the same rule and account
PASS  every row has evidence
PASS  every row has an action

Your counts by finding_type (for your report, not a score):
  LEAVER_ENABLED         9
  POST_EXIT_ACTIVITY     3
  CONTRACTOR_EXPIRED     3
  EXCESS_ROLE            8
  DORMANT                11
  UNMATCHED_ACCOUNT      4
  UNREGISTERED_SERVICE   3
  ORPHANED_OWNER         1
  SOD_CONFLICT           6

17 PASS, 0 FAIL
```
