"""Independent replay. Run python3 blind.py beside sites.csv and raw/."""
from bisect import bisect_left
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import gzip
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
DAYS = range(-15, 16)
EPS = Decimal("1e-8")


def observations(day, sites):
    values = {s: {} for s in sites}
    series = {s: set() for s in sites}
    for path in sorted((ROOT / "raw").glob(day + "_*.json.gz")):
        with gzip.open(path, "rt") as f:
            for r in json.load(f):
                s = r["monitoring_location_id"]
                if s not in sites or r["parameter_code"] != "00010":
                    continue
                series[s].add(r["time_series_id"])
                if r["approval_status"] != "Approved" or r["value"] is None:
                    continue
                assert r["unit_of_measure"] == "degC"
                t = datetime.fromisoformat(r["time"])
                assert t.tzinfo is not None
                v = Decimal(r["value"])
                assert v.is_finite() and values[s].setdefault(t, v) == v
    print("ambiguous", sorted(s for s in sites if len(series[s]) > 1))
    print("missing", sorted(s for s in sites if not series[s]))
    return {s: values[s] for s in sites if len(series[s]) == 1}


def panel(data, peaks, shift):
    result = {}
    for s, obs in data.items():
        times = sorted(obs)
        rows = []
        for d in DAYS:
            temps = []
            for minute in (-105, -30, 45, 120):
                goal = peaks[s] + timedelta(days=d, minutes=minute + shift)
                j = bisect_left(times, goal)
                pair = times[max(j-1, 0):j+1]
                if not pair:
                    break
                t = min(pair, key=lambda t: (abs(t-goal), t))
                if abs(t-goal) > timedelta(minutes=10):
                    break
                temps.append(obs[t])
            if len(temps) != 4:
                break
            a, b, c, e = temps
            rows.append((b-a, c-b, e-c, ((b-a)+(e-c))/2 - (c-b)))
        if len(rows) == 31:
            result[s] = rows
    return result


def report(rows):
    centered = {}
    for s, seq in rows.items():
        baseline = median(r[3] for r in seq)
        centered[s] = [r[3] - baseline for r in seq]

    def evaluate(drop=None):
        daily = [median(v[i] for s, v in centered.items() if s != drop)
                 for i in range(31)]
        rank = sum(x >= daily[15] - EPS for x in daily)
        return daily[15], rank, max((x, i-15) for i, x in enumerate(daily) if i != 15)

    score, rank, other = evaluate()
    print("n", len(rows), "score", score, "rank", rank, "best other", str(other[0]), "offset", other[1])
    print("event medians (changes, raw score)", *[median(v[15][i] for v in rows.values()) for i in range(4)])
    drops = [evaluate(s) for s in rows]
    print("drop one: ranks", sorted(set(x[1] for x in drops)), "score range",
          min(x[0] for x in drops), max(x[0] for x in drops))
    return score, rank


def main():
    with (ROOT / "sites.csv").open() as f:
        manifest = list(csv.DictReader(f))
    passed, flag = True, False
    retained = []
    for day in ("2017-08-21", "2024-04-08"):
        print(day)
        subset = [r for r in manifest if r["day"] == day]
        base = datetime.fromisoformat(day).replace(tzinfo=timezone.utc)
        peaks = {r["site"]: base + timedelta(minutes=int(r["peak"])) for r in subset}
        assert len(subset) == len(peaks) == len(set(r["huc"] for r in subset)) == 45
        assert all(float(r["mag"]) >= .90 and 0 < float(r["area"]) <= 500 for r in subset)
        data = observations(day, peaks)
        target = panel(data, peaks, 0)
        retained.append(set(target))
        print("target")
        score, rank = report(target)
        passed &= len(target) >= 12 and score > 0 and rank == 1
        print("early")
        early = panel({s: data[s] for s in target}, peaks, -360)
        flag |= report(early)[1] == 1
        if early.keys() != target.keys():
            print("target restricted to early sites")
            report({s: target[s] for s in early})
    print("retained overlap", len(set.intersection(*retained)))
    print("success", passed, "specificity flag", flag)


if __name__ == "__main__":
    main()
