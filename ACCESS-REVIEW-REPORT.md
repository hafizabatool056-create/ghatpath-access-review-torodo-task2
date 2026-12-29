# Q3 2026-27 User Access Review — Ghatpath Coach Lines (fictional)

Prepared by: Maryam Batool · Date: 29 December 2026 · Review date: 30 November 2026

## 1. Summary

I reviewed 261 accounts in four systems against HR and contractor records and raised 48 findings: 3 Critical, 22 High, 12 Medium and 11 Low.
Two former employees have activity after their exit: Aarti Deshpande (VPN and directory) and Ashwini Ghorpade (Booking Console).
**Today:** disable all accounts of both people, keep the logs and open a possible incident (see `ESCALATION.md`).

## 2. Findings by type and system

| finding_type | directory | booking_console | finance | vpn | booking_console+finance | Total |
| --- | --- | --- | --- | --- | --- | --- |
| POST_EXIT_ACTIVITY | 1 | 1 | 0 | 1 | 0 | 3 |
| LEAVER_ENABLED | 2 | 3 | 1 | 3 | 0 | 9 |
| CONTRACTOR_EXPIRED | 1 | 1 | 0 | 1 | 0 | 3 |
| UNMATCHED_ACCOUNT | 1 | 1 | 1 | 1 | 0 | 4 |
| SOD_CONFLICT | 0 | 2 | 2 | 0 | 2 | 6 |
| EXCESS_ROLE | 0 | 4 | 3 | 1 | 0 | 8 |
| UNREGISTERED_SERVICE | 1 | 1 | 1 | 0 | 0 | 3 |
| ORPHANED_OWNER | 1 | 0 | 0 | 0 | 0 | 1 |
| DORMANT | 6 | 2 | 1 | 2 | 0 | 11 |
| **Total** | 13 | 15 | 9 | 9 | 2 | 48 |

## 3. Top three risks

**1. Former staff accounts in use.** Aarti Deshpande's VPN account was used twice after 14 November, from a new address, with far more bytes_out than before. Ashwini Ghorpade's Booking Console login was used on 2 November. Company data, bookings and money could be exposed. *Fix:* disable, preserve logs, investigate, and make HR exit notices close all four systems the same day.

**2. Weak control over payments.** Rakesh Kamat (GCL0093) can create and approve a payment. Ganesh Naik (GCL0013) can add a supplier and approve payments to it. A leaver (GCL0182) can still create payments, a Depot Supervisor (GCL0040) kept finance roles after a job change, GCL0999 matches nobody, and ACCTSHARED cannot be traced to one person. A false supplier payment could go out unnoticed. *Fix:* remove the extra and conflicting roles, disable GCL0182 and GCL0999, replace the shared login, and check recent payments.

**3. Refunds and anonymous sales.** Two Refunds Officers can approve a refund and create its bank payment. Two Call Centre staff can raise and approve a refund. `training01` and `relief.counter` can initiate refunds with no accountable person. *Fix:* separate the roles, disable `training01`, and register or disable `relief.counter`.

## 4. Problems in the role matrix itself

- **SOD-4 comes from the matrix:** Refunds Officer is given `refund_approver` and `payment_creator`. This produces both SOD-4 findings. *Suggestion:* remove finance payment roles from Refunds Officer and let Accounts Executive create refund payments.
- **SOD-2 comes from the matrix:** Finance Manager is given `vendor_master` and `payment_approver`. *Suggestion:* move `vendor_master` to another finance role, with a second person checking supplier changes.
- SOD-1 (GCL0093) and both SOD-3 findings do not come from the matrix; those roles are extra.
- Outside the rules: `FINBANKUPLOAD` is registered but holds `payment_creator`, and its owner also approves payments. I suggest reviewing this.
- Several extra roles follow job changes (Kedar Chougule, Sameer Dessai, Ajay Chavan). Role removal should be part of every job change.

## 5. Problems in the data

| Problem | Example (file: value) | What I did |
| --- | --- | --- |
| Two HR date formats | `hr_roster.csv`: `19-01-2026` and `2026-09-30` | Parsed both |
| Repeated employee_id (rehire) | `hr_roster.csv`: GCL-0060, `Left` and `Active` rows | Used latest `join_date` |
| Name styles and spacing | `hr_roster.csv`: `CHAVAN, Aditya`, ` Prakash  Bhosale` | Normalised before matching |
| Blank employee_id | `directory_accounts.csv`: `nikhil.more` | Matched by full name, only if unique |
| Old email domain | `booking_console_users.csv`: `anand.lokhande@ghatpathcoaches.example` | Treated as same mailbox |
| Mixed case in login | `booking_console_users.csv`: `Aarti.bhosale@ghatpath.example` | Case-insensitive match |
| Day/month dates in IST | `booking_console_users.csv`: `02/11/2026 10:12` | Read as 2 November IST |
| UTC changes the day | `vpn_sessions.csv`: `2026-11-14T19:05:33Z` is 15 Nov IST | Converted before comparing |
| Locked is still enabled | `booking_console_users.csv`: `pallavi.hiremath@…` | Counted as enabled |
| Different yes/no and role separators | `TRUE`, `Y`, `yes`; `;` and `\|` | Handled per system |
| Finance code has no hyphen | `finance_users.csv`: `GCL0182` | Mapped to GCL-0182 |

## 6. Method

Python 3 standard library (`review.py`). One current record per person, then accounts matched in the order of section 6 of the standard, then AR-1 to AR-8, SOD-1 to SOD-4 and the precedence rules.

| matched_by | Accounts |
| --- | --- |
| employee_id | 99 |
| directory_email | 90 |
| vpn_username | 29 |
| user_code | 13 |
| name | 11 |
| contractor_email | 1 |
| non_person | 12 |
| unmatched (4 enabled and reported, 2 disabled) | 6 |
| **Total** | 261 |

To repeat: run `python review.py`, then `python tools/check_findings.py findings.csv`.

## 7. Limits

- The account exports show only the last login, so earlier post-exit logins may be hidden. VPN history starts on 1 September 2026.
- No activity logs show what was done in any system, and dormancy is judged per account, not per person.
- The review relies on HR records being correct and on the 30 November snapshot.
- The checker tests the file's shape only, not whether findings are complete or right.
- Next time: full sign-in logs, finance and refund transaction logs, and a sign-off from each manager.
