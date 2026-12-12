#!/usr/bin/env python3
# verify_v4.py - did the fault change the program's own stats? (the v4 counterpart of the
# Prometheus verification of v2 and v3)
#
#   verify_v4.py <run_dir> <kpi> <up|down> <factor> [median|p90] [--min <floor>] [--plot <png>]
#
# --min (T0.8, 12-12-2026): for an upward check, the value during the fault must ALSO reach this floor. Without it a
# quiet value of 0 makes the factor meaningless (any value above 0 counts), which fails a count that is small but not
# zero in healthy runs (accept_herd: 0-13 failed accepts a second without the fault). Default: no floor.
#
# Each v4 program prints one line per second with key=value pairs. The KPI's median over the
# last 40 s before the injection is compared with its median from 20 s after the injection to the
# end of the fault window. A KPI written "m:<column>" is read from metrics.csv (the sampler) instead
# (or their 90th percentiles, for a fault that hits only some seconds:
# io_stall freezes 2 s in every 6 s, so most seconds look normal). A fault run is "confirmed" when the KPI moved by FACTOR in the expected
# direction; a healthy run is "quiet" when it did not. Anything else is "unconfirmed" or "moved".
#
# --plot (added 08-12-2026, the v4 counterpart of the applications' verification.png): the KPI per second with
# the fault window, the two compared windows and their values, and below it the sampler's program and host
# numbers (CPU, threads in D state, disk reads, memory), so a side effect shows even when the KPI hides it.
import datetime
import json
import re
import statistics
import sys

args = [x for x in sys.argv[1:] if x != "--plot"]
png = sys.argv[sys.argv.index("--plot") + 1] if "--plot" in sys.argv else None
if png:
    args.remove(png)
floor = None
if "--min" in args:
    i = args.index("--min")
    floor = float(args[i + 1])
    del args[i:i + 2]
run, kpi, direction, factor = args[0], args[1], args[2], float(args[3])
stat = args[4] if len(args) > 4 else "median"
gt = json.load(open(f"{run}/ground_truth.json"))["fault"]
a = datetime.datetime.strptime(gt["injection_start_utc"], "%Y-%m-%dT%H:%M:%SZ")
b = datetime.datetime.strptime(gt["injection_end_utc"], "%Y-%m-%dT%H:%M:%SZ")
before, during = [], []


def rows():
    """(time, value) pairs of the KPI, from the program's stats lines or from the sampler."""
    if kpi.startswith("m:"):
        import csv
        for r in csv.DictReader(open(f"{run}/metrics.csv")):
            try:
                yield datetime.datetime.strptime(r["utc"], "%Y-%m-%dT%H:%M:%SZ"), float(r[kpi[2:]])
            except (KeyError, ValueError):
                pass
        return
    for line in open(f"{run}/logs/program.log", errors="replace"):
        m = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\S* .*\b" + re.escape(kpi) + r"=([-0-9.]+)", line)
        if m:
            yield datetime.datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S"), float(m.group(2))


series = list(rows())
for t, v in series:
    if -40 <= (t - a).total_seconds() < 0:
        before.append(v)
    elif 20 <= (t - a).total_seconds() and t < b:
        during.append(v)
res = {"kpi": kpi, "statistic": stat, "direction": direction, "factor": factor, "mode": gt["mode"], "n_before": len(before), "n_during": len(during)}
if len(before) < 10 or len(during) < 5:      # a starved program prints less often (Python under its GIL)
    res.update(verdict="no_data", note="too few stats lines: did the program stop printing?")
else:
    pick = statistics.median if stat == "median" else (lambda x: sorted(x)[min(len(x) - 1, int(0.9 * len(x)))])
    mb, md = pick(before), pick(during)
    moved = (md >= factor * max(mb, 1e-9)) if direction == "up" else (md <= max(mb, 1e-9) / factor)
    if floor is not None and direction == "up":
        moved = moved and md >= floor
        res["floor"] = floor
    res.update(before_median=mb, during_median=md)
    res["verdict"] = ("confirmed" if moved else "unconfirmed") if gt["mode"] == "fault" else ("moved" if moved else "quiet")
print(json.dumps(res, indent=2))


def plot(path):
    import csv
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rel = lambda t: (t - a).total_seconds()                                  # noqa: E731
    m = []
    try:
        for r in csv.DictReader(open(f"{run}/metrics.csv")):
            try:
                m.append((rel(datetime.datetime.strptime(r["utc"], "%Y-%m-%dT%H:%M:%SZ")), r))
            except (KeyError, ValueError):
                pass
    except OSError:
        pass
    panels = [("cpu_cores", "program CPU (cores)"), ("dstate", "threads in D state"),
              ("read_mb_per_s", "program disk reads (MB/s)"), ("rss_mb", "program memory (MB)")]
    fig, axes = plt.subplots(1 + len(panels), 1, figsize=(10, 2.2 * (1 + len(panels))), sharex=True)
    span = (b - a).total_seconds()
    for ax in axes:
        ax.axvspan(0, span, color="tab:red", alpha=0.08 if gt["mode"] == "fault" else 0.03, lw=0)
        ax.axvline(0, color="tab:red", lw=0.8, ls="--"); ax.axvline(span, color="tab:red", lw=0.8, ls="--")
    ax = axes[0]
    ax.plot([rel(t) for t, _ in series], [v for _, v in series], color="black", lw=1)
    ax.axvspan(-40, 0, color="tab:blue", alpha=0.12, lw=0, label="baseline window")
    ax.axvspan(20, span, color="tab:orange", alpha=0.15, lw=0, label="measured window")
    if "before_median" in res:
        ax.hlines(res["before_median"], -40, 0, color="tab:blue", lw=2)
        ax.hlines(res["during_median"], 20, span, color="tab:orange", lw=2)
    ax.set_ylabel(kpi, fontsize=8); ax.legend(fontsize=7, loc="upper left")
    ax.set_title(f"{run.rstrip('/').split('/')[-1]}: {res['verdict']}  ({kpi} {stat} "
                 f"{res.get('before_median', '?')} -> {res.get('during_median', '?')}, needs x{factor:g} {direction})", fontsize=9)
    for ax, (col, label) in zip(axes[1:], panels):
        xs, ys = [], []
        for x, r in m:
            try:
                ys.append(float(r[col])); xs.append(x)
            except (KeyError, ValueError):
                pass
        ax.plot(xs, ys, lw=0.9, color="tab:gray"); ax.set_ylabel(label, fontsize=8)
    axes[-1].set_xlabel("seconds from the injection (red: fault window; healthy runs mark the same times)", fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=90); plt.close(fig)


if png:
    try:
        plot(png)
    except Exception as e:                                                  # noqa: BLE001
        print(f"plot failed: {e}", file=sys.stderr)
