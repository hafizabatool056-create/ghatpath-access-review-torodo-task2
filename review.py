#!/usr/bin/env python3
"""Ghatpath Q3 2026-27 user access review. Run from the repository root: python review.py"""
import collections, csv, re
from datetime import date, datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
REVIEW = date(2026, 11, 30)
WINDOW = date(2026, 9, 1)          # activity on/after this IST day is recent
NEW_LIMIT = date(2026, 10, 31)     # never used + created before this = dormant

def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def hr_date(s):
    s = s.strip()
    if not s:
        return None
    return datetime.strptime(s, "%Y-%m-%d" if s[4] == "-" else "%d-%m-%Y").date()

def utc(s):
    if not s.strip():
        return None
    s = s.replace(" UTC", "").replace("T", " ").rstrip("Z")
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).astimezone(IST)

def fmt(t):
    return t.strftime("%d %b %Y %H:%M IST") if t else "never"

def day(d):
    return d.strftime("%d %b %Y")

def clean_name(s):
    if "," in s:
        last, first = s.split(",", 1)
        s = first + " " + last
    return " ".join(s.lower().split())

# ---- people ----
history = collections.defaultdict(list)
for row in read("hr/hr_roster.csv"):
    history[row["employee_id"].strip()].append(row)
people = {}
for pid, rows in history.items():
    r = max(rows, key=lambda x: hr_date(x["join_date"]))
    end = hr_date(r["exit_date"])
    people[pid] = dict(name=" ".join(r["full_name"].split()), title=r["job_title"], start=hr_date(r["join_date"]),
                       end=end, gone="leaver" if r["status"] == "Left" and end and end <= REVIEW else None)
contractors = read("hr/contractors.csv")
for c in contractors:
    end = hr_date(c["access_end"])
    people[c["contractor_id"]] = dict(name=c["full_name"], title=c["contractor_role"], start=hr_date(c["access_start"]),
                                      end=end, gone="expired" if end < REVIEW else None, sponsor=c["sponsor_employee_id"])
by_name = collections.defaultdict(set)
for pid, p in people.items():
    by_name[clean_name(p["name"])].add(pid)
work_email = {c["work_email"].lower(): c["contractor_id"] for c in contractors}

# ---- accounts and identity matching (policy section 6) ----
accounts = []
def add(system, name, person_kind, enabled, pid, how, roles, seen, created=None):
    if not person_kind:
        pid, how = None, "non_person"
    elif pid not in people:
        pid, how = None, "unmatched"
    accounts.append(dict(system=system, name=name, person=person_kind, enabled=enabled, pid=pid, how=how,
                         roles=roles, seen=seen, created=created))

dir_by_user, dir_by_email = {}, {}
def mail(e):
    return e.strip().lower().replace("@ghatpathcoaches.example", "@ghatpath.example")

for a in read("exports/directory_accounts.csv"):
    person = a["account_type"] == "user"
    pid, how = a["employee_id"].strip(), "employee_id"
    if not pid:
        pid, how = work_email.get(a["email"].lower()), "contractor_email"
    if not pid:
        found = by_name.get(clean_name(a["display_name"]), set())
        pid, how = (next(iter(found)) if len(found) == 1 else None), "name"
    add("directory", a["username"], person, a["enabled"] == "TRUE", pid, how, [], utc(a["last_logon_utc"]),
        utc(a["created_utc"]).date())
    if person:
        dir_by_user[a["username"].lower()] = dir_by_email[mail(a["email"])] = accounts[-1]["pid"]

for a in read("exports/booking_console_users.csv"):
    email, t = mail(a["login_email"]), a["last_login_ist"].strip()
    pid, how = dir_by_email.get(email), "directory_email"
    if not pid:
        pid, how = work_email.get(email), "contractor_email"
    seen = datetime.strptime(t, "%d/%m/%Y %H:%M").replace(tzinfo=IST) if t else None
    add("booking_console", a["login_email"], a["user_type"] == "staff", a["status"] in ("Active", "Locked"),
        pid, how, a["roles"].split(";"), seen)

for a in read("exports/finance_users.csv"):
    code = a["user_code"]
    pid = code[:3] + "-" + code[3:] if re.fullmatch(r"GCL\d{4}", code) else None
    add("finance", code, a["type"] == "named", a["active"] == "Y", pid, "user_code", a["roles"].split("|"),
        utc(a["last_login"]))

sessions = collections.defaultdict(list)
for s in read("exports/vpn_sessions.csv"):
    sessions[s["username"].lower()].append(s)
for a in read("exports/vpn_accounts.csv"):
    u = a["username"].lower()
    starts = [utc(s["start_utc"]) for s in sessions[u]]
    add("vpn", a["username"], True, a["enabled"] == "yes", dir_by_user.get(u), "vpn_username", [a["group"]],
        max(starts, default=None), hr_date(a["created_on"]))
missing = set(sessions) - {a["name"].lower() for a in accounts if a["system"] == "vpn"}
assert not missing, f"sessions without a VPN account: {missing}"

with open("identity_map.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["system", "account", "person_id", "matched_by"])
    w.writerows([a["system"], a["name"], a["pid"] or "", a["how"]] for a in accounts)

# ---- rules (policy section 7) ----
ACTION = {
    "POST_EXIT_ACTIVITY": "Escalate to the security lead today as a possible incident. Disable all of the person's accounts. Keep all logs. Do not contact the former employee.",
    "LEAVER_ENABLED": "Disable within 1 working day.",
    "CONTRACTOR_EXPIRED": "Disable within 1 working day and tell the sponsor.",
    "UNMATCHED_ACCOUNT": "Disable within 1 working day unless an owner is found and recorded.",
    "SOD_CONFLICT": "Remove one of the two roles, or record a signed exception with a compensating control.",
    "EXCESS_ROLE": "Remove the extra roles within 5 working days.",
    "UNREGISTERED_SERVICE": "Register with an owner within 5 working days, or disable.",
    "ORPHANED_OWNER": "Assign a new owner within 5 working days.",
    "DORMANT": "Ask the manager to confirm the need; disable if there is no reply in 10 working days.",
}
SEVERITY = dict(POST_EXIT_ACTIVITY="Critical", LEAVER_ENABLED="High", CONTRACTOR_EXPIRED="High",
                UNMATCHED_ACCOUNT="High", SOD_CONFLICT="High", EXCESS_ROLE="Medium",
                UNREGISTERED_SERVICE="Medium", ORPHANED_OWNER="Medium", DORMANT="Low")
findings = []
def find(kind, rule, system, account, pid, evidence, action=None):
    findings.append([kind, rule, system, account, pid or "", evidence, SEVERITY[kind], action or ACTION[kind]])

register = {(r["system"], r["account"].lower()): r for r in read("policy/service_accounts_register.csv")}
matrix = {r["job_title"]: r for r in read("policy/role_matrix.csv")}

for a in accounts:
    s, n, p = a["system"], a["name"], people.get(a["pid"])
    if p and p["gone"]:
        if s == "vpn":
            late = [x for x in sessions[n.lower()] if utc(x["start_utc"]).date() > p["end"]]
            text = "; ".join(f"{fmt(utc(x['start_utc']))} from {x['client_ip']}, bytes_in {x['bytes_in']}, bytes_out {x['bytes_out']}" for x in late)
        else:
            late = [a["seen"]] if a["seen"] and a["seen"].date() > p["end"] else []
            text = "last login " + fmt(a["seen"])
        if late:
            find("POST_EXIT_ACTIVITY", "AR-2", s, n, a["pid"],
                 f"{p['name']}'s access ended {day(p['end'])}; activity after that: {text}.")
    if not a["enabled"]:
        continue
    if not a["person"]:
        reg = register.get((s, n.lower()))
        if s == "finance" and n == "ACCTSHARED":
            find("UNREGISTERED_SERVICE", "AR-7", s, n, None,
                 f"Enabled shared login in finance (roles {', '.join(a['roles'])}, last login {fmt(a['seen'])}); shared finance logins are never allowed.",
                 "Register with an owner within 5 working days, or disable. In finance, replace the shared login with named accounts.")
        elif not reg:
            find("UNREGISTERED_SERVICE", "AR-7", s, n, None,
                 f"Enabled non-person account that is not in the service account register for {s}; last activity {fmt(a['seen'])}.")
        continue
    if not p:
        find("UNMATCHED_ACCOUNT", "AR-6", s, n, None,
             f"Enabled person account that matches no employee or contractor under section 6; last activity {fmt(a['seen'])}.")
        continue
    if p["gone"] == "leaver":
        find("LEAVER_ENABLED", "AR-1", s, n, a["pid"],
             f"{p['name']} left on {day(p['end'])}; the account is still enabled (last activity {fmt(a['seen'])}).")
        continue
    if p["gone"] == "expired":
        find("CONTRACTOR_EXPIRED", "AR-3", s, n, a["pid"],
             f"{p['name']}'s access ended {day(p['end'])}; the account is still enabled. Sponsor: {p['sponsor']} {people[p['sponsor']]['name']}.")
        continue
    if s != "directory":
        allowed = set(re.split(r"[;|]", matrix[p["title"]][s])) - {"none"}
        extra = [r for r in a["roles"] if r not in allowed]
        if extra:
            what = "VPN group" if s == "vpn" else "role(s)"
            why = "the matrix allows no access to this system" if not allowed else "not listed in the matrix"
            find("EXCESS_ROLE", "AR-4", s, n, a["pid"],
                 f"{p['name']} is {p['title']}; extra {what} {', '.join(extra)} ({why}).")
    created = a["created"] or p["start"]
    if a["seen"] is None:
        # VPN: no session in the file only shows no use since 1 Sep
        dormant = created < NEW_LIMIT
    else:
        dormant = a["seen"].date() < WINDOW
    if dormant:
        last = ("no session since 01 Sep 2026" if s == "vpn" and not a["seen"] else "last activity " + fmt(a["seen"]))
        find("DORMANT", "AR-5", s, n, a["pid"],
             f"{p['name']}: enabled, {last}; " + (f"account created {day(a['created'])}." if a["created"] else f"joined {day(p['start'])}."))

# Segregation of duties: person accounts, enabled, person not removed under AR-1/AR-3
held = collections.defaultdict(dict)
for a in accounts:
    if a["enabled"] and a["person"] and a["pid"] and not people[a["pid"]]["gone"]:
        for role in a["roles"]:
            held[a["pid"]][(a["system"], role)] = a["name"]
for rule in read("policy/sod_rules.csv"):
    ka, kb = (rule["system_a"], rule["role_a"]), (rule["system_b"], rule["role_b"])
    for pid, h in sorted(held.items()):
        if ka in h and kb in h:
            same = ka[0] == kb[0]
            find("SOD_CONFLICT", rule["rule_id"], ka[0] if same else ka[0] + "+" + kb[0],
                 h[ka] if same else h[ka] + "; " + h[kb], pid,
                 f"{people[pid]['name']} ({people[pid]['title']}) holds both {ka[1]} and {kb[1]}. {rule['why']}")

for (system, name), r in register.items():
    owner = r["owner_employee_id"]
    p = people.get(owner)
    if not p or p["gone"]:
        a = next(x for x in accounts if x["system"] == system and x["name"].lower() == name)
        state = "enabled" if a["enabled"] else "disabled"
        find("ORPHANED_OWNER", "AR-8", system, a["name"], owner,
             (f"Registered owner {owner} {p['name']} left on {day(p['end'])}" if p else f"Registered owner {owner} is not in HR")
             + f"; the account ({r['purpose']}) is {state}.")

ORDER = list(SEVERITY)
findings.sort(key=lambda f: (ORDER.index(f[0]), f[2], f[3]))
with open("findings.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("finding_id,finding_type,rule_ref,system,account,person_id,evidence,severity,action".split(","))
    w.writerows([f"F-{i:03d}", *row] for i, row in enumerate(findings, 1))
print(len(accounts), "accounts,", len(findings), "findings")
print(dict(collections.Counter(a["how"] for a in accounts)))
