# Escalation: activity after exit

**To:** Security lead · **From:** Maryam Batool · **Data as of:** 30 November 2026, 09:00 IST · **Priority:** today

Two former employees have activity on their accounts after their last working day. Please treat both as possible incidents. The logs do not show who used the accounts or why.

## 1. Aarti Deshpande (GCL-0181), Fleet Engineer. Last working day: 14 November 2026

**VPN account `aarti.deshpande`** (enabled)

| Session | Start (IST) | End (IST) | Client IP | bytes_in | bytes_out |
| --- | --- | --- | --- | --- | --- |
| VS100227 | 15 Nov 00:35:33 | 15 Nov 03:18:02 | 192.0.2.201 | 2,118,004 | 389,551,210 |
| VS100247 | 21 Nov 22:10:12 | 21 Nov 23:32:40 | 192.0.2.201 | 1,004,877 | 612,904,335 |

**Directory account `aarti.deshpande`** (enabled): last logon 21 Nov 2026 22:11:07, 55 seconds after VS100247 started.

**What differs from before:** her sessions on 6 Oct, 23 Oct and 10 Nov came from 198.51.100.23, each with about 41 MB bytes_in and 2.3 MB bytes_out.

**Also seen:** `vinayak.pujari` connected from 192.0.2.201 on 29 Nov 11:05 IST (VS100264). That account connects from many different addresses, so this alone shows nothing. Please check it.

## 2. Ashwini Ghorpade (GCL-0138), Counter Clerk. Last working day: 31 October 2026

**Booking Console account `ashwini.ghorpade@ghatpath.example`** (Active, role `agent`): last login **2 Nov 2026 10:12 IST**. Her directory account is already disabled. The export has no IP address and no list of actions for this login.

## Immediate steps

1. Disable all accounts of both people today: Aarti's VPN and directory accounts, and Ashwini's Booking Console account.
2. Keep all logs: VPN, directory sign-in and Booking Console records. Do not delete any account.
3. Do not contact the former employees.

## To find out next

- What did the VPN address 192.0.2.201 reach during the two sessions, and what data moved?
- What was sold, refunded or viewed under Ashwini's login on 2 November?
- Were there other logins between the dates above? The account exports show only the last one.
