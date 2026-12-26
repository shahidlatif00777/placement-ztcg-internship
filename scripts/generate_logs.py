#!/usr/bin/env python3
"""Deterministic synthetic auth/API security logs (JSON Lines). All data is fake."""
import argparse
import json
import random
from datetime import datetime, timedelta, timezone

START = datetime(2026, 1, 5, 9, 0, tzinfo=timezone.utc)
USERS = {f"user{i:02d}": 1000 + i for i in range(1, 21)}  # name -> own account id
# RFC 5737 documentation ranges: never real hosts
NORMAL_IPS = [f"192.0.2.{i}" for i in range(10, 60)]
BRUTE_IP, SPRAY_IP, IDOR_IP = "203.0.113.66", "198.51.100.23", "198.51.100.77"
AGENTS = ["Mozilla/5.0 (Windows NT 10.0)", "Mozilla/5.0 (Macintosh)", "ExampleMobile/2.1"]


def event(ts, kind, user, ip, method, path, status, label, agent):
    return {"timestamp": ts, "event_type": kind, "user": user, "src_ip": ip,
            "method": method, "path": path, "status": status,
            "user_agent": agent, "label": label}


def generate(seed=42, baseline=500):
    rng = random.Random(seed)
    events = []
    at = lambda s: START + timedelta(seconds=s)
    home = {u: (NORMAL_IPS[i], rng.choice(AGENTS)) for i, u in enumerate(USERS)}

    # Normal traffic, including occasional mistyped passwords
    for _ in range(baseline):
        user = rng.choice(list(USERS))
        ip, ua = home[user]
        t = at(rng.uniform(0, 3600))
        roll = rng.random()
        if roll < 0.20:
            ok = rng.random() > 0.08
            events.append(event(t, "auth", user, ip, "POST", "/api/login",
                                200 if ok else 401, "benign", ua))
        else:
            path = f"/api/accounts/{USERS[user]}" + rng.choice(["", "/orders", "/profile"])
            status = 404 if rng.random() < 0.02 else 200
            events.append(event(t, "api", user, ip, "GET", path, status, "benign", ua))

    # Brute force: one account, many fast failures, then rate limiting
    t = 600.0
    for i in range(40):
        t += rng.uniform(0.5, 2)
        events.append(event(at(t), "auth", "user07", BRUTE_IP, "POST", "/api/login",
                            401 if i < 30 else 429, "brute_force", "python-requests/2.x"))

    # Password spray: many accounts, one attempt each, slower
    t = 1500.0
    for user in USERS:
        t += rng.uniform(15, 40)
        events.append(event(at(t), "auth", user, SPRAY_IP, "POST", "/api/login",
                            401, "password_spray", AGENTS[0]))

    # IDOR: a logged-in user walks other users' account ids
    ua, t = "curl/8.x", 2400.0
    events.append(event(at(t), "auth", "user13", IDOR_IP, "POST", "/api/login",
                        200, "idor_setup", ua))
    for account in range(1001, 1031):
        if account == USERS["user13"]:
            continue
        t += rng.uniform(1, 5)
        # 1004 and 1009 simulate a broken authorisation check (successful IDOR)
        status = 404 if account > 1020 else 200 if account in (1004, 1009) else 403
        events.append(event(at(t), "api", "user13", IDOR_IP, "GET",
                            f"/api/accounts/{account}", status, "idor_probe", ua))

    events.sort(key=lambda e: e["timestamp"])
    for n, e in enumerate(events, 1):
        e["timestamp"] = e["timestamp"].isoformat(timespec="milliseconds")
        e["event_id"] = f"evt-{n:05d}"
    return events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--baseline", type=int, default=500)
    p.add_argument("--out", default="data/sample_auth_api.jsonl")
    a = p.parse_args()
    events = generate(a.seed, a.baseline)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(e) + "\n" for e in events)
    print(f"Wrote {len(events)} events to {a.out}")


if __name__ == "__main__":
    main()
