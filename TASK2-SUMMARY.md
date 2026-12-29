# Task 2: Quarterly User Access Review

Ghatpath Coach Lines (fictional). Review date: 30 November 2026. Times are in IST.

**Scope:** people who have left, and contractors whose access has ended, with an account still switched on in the directory, Booking Console, Finance System or VPN. A Locked Booking Console account counts as switched on.

## Access to remove

| # | Person | System | Account | Problem | What to do |
|---|---|---|---|---|---|
| 1 | Aarti Deshpande (GCL-0181) | VPN | aarti.deshpande | Left 14 Nov. Still on, and **used after leaving**: 15 Nov 00:35 and 21 Nov 22:10. | **Today:** escalate to the security lead, disable all her accounts, keep all logs. Do not contact her. |
| 2 | Aarti Deshpande (GCL-0181) | Directory | aarti.deshpande | Still on. Last logon 21 Nov 22:11, **after leaving**. | Same as row 1. |
| 3 | Ashwini Ghorpade (GCL-0138) | Booking Console | ashwini.ghorpade@ghatpath.example | Left 31 Oct. Still on, and **logged in after leaving**: 2 Nov 10:12. | **Today:** escalate to the security lead, disable all her accounts, keep all logs. Do not contact her. |
| 4 | Harshad Shaikh (GCL-0182) | Finance | GCL0182 | Left 16 Oct. Still on, with roles ap_clerk, payment_creator, gl_viewer. | Disable within 1 working day. |
| 5 | Harshad Shaikh (GCL-0182) | Directory | harshad.shaikh | Left 16 Oct. Still on. | Disable within 1 working day. |
| 6 | Harshad Shaikh (GCL-0182) | VPN | harshad.shaikh | Left 16 Oct. Still on. | Disable within 1 working day. |
| 7 | Madhuri Gavade (GCL-0037) | VPN | madhuri.gavade | Left 30 Sep. Still on. | Disable within 1 working day. |
| 8 | Nikhil Ghorpade (GCL-0028) | Booking Console | nikhil.ghorpade@ghatpath.example | Left 14 Aug. Still on. | Disable within 1 working day. |
| 9 | Pallavi Hiremath (GCL-0049) | Booking Console | pallavi.hiremath@ghatpath.example | Left 30 Oct. Locked, so still counts as on. Has refund_initiator. | Disable within 1 working day (locking is not enough). |
| 10 | Kailas Sawant (CTR-12, contractor) | VPN | ext.kailas.sawant | Access ended 15 Nov. Still on. | Disable within 1 working day and tell the sponsor, Vishal Gaonkar. |
| 11 | Seema Pujari (CTR-04, contractor) | Directory | ext.seema.pujari | Access ended 31 Oct. Still on. | Disable within 1 working day and tell the sponsor, Rajesh Mane. |
| 12 | Seema Pujari (CTR-04, contractor) | Booking Console | ext.seema.pujari@ghatpath.example | Access ended 31 Oct. Still on. | Disable within 1 working day and tell the sponsor, Rajesh Mane. |

## Message to the IT team

Hi all,

I've finished the leaver and contractor check. Could you help with these?

**Most urgent: Aarti Deshpande, today.** Her last working day was 14 November, but her account was used to connect to the VPN twice after that:

- 15 Nov 00:35 to 03:18, from 192.0.2.201, bytes_out about 390 MB
- 21 Nov 22:10 to 23:32, from 192.0.2.201, bytes_out about 613 MB

Her three earlier sessions in the VPN log came from a different address (198.51.100.23), with about 2 MB bytes_out each. Her directory account also shows a logon on 21 Nov at 22:11. This needs to go to the security lead as a possible incident. Please disable all her accounts, keep the logs and don't contact her. The logs don't show who was using the account or why.

One more thing to check: the VPN log also shows vinayak.pujari connecting from 192.0.2.201 on 29 November. I don't know what that means yet, so please keep that record too.

**Also today:** Ashwini Ghorpade's Booking Console account was used on 2 November, after her last day (31 October). The same steps apply.

**Next working day:** please disable the other accounts in the table. Start with Harshad Shaikh's Finance account, which can still create payments. For the two contractors, please also tell their sponsors.

Thank you!

## How I checked

- Took leavers from `hr/hr_roster.csv` and ended contracts from `hr/contractors.csv`. Contractors count as expired only if `access_end` is before 30 November.
- Komal Salunkhe (GCL-0060) has an old "Left" row and a newer "Active" row (joined 2 February 2026). I used the newer one, so she is not in the table.
- Converted UTC times to IST before comparing them with leaving dates. Booking Console dates are day/month/year and already in IST.
- Matched directory accounts by employee ID or contractor email, VPN and Booking Console accounts through the directory account, and Finance accounts by user code.
- This list covers leavers and ended contracts only. It is not a full review of roles, shared logins or unused accounts.
