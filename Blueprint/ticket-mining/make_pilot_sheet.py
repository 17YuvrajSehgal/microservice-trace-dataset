#!/usr/bin/env python3
"""Make the owner's labelling sheet for the 50-ticket pilot of task T0.0 (run locally; prints no ticket content).

Draws 50 random tickets (fixed seed) from those the keyword filter keeps and writes, into the git-ignored output
folder: a CSV for the owner's labels and a text file with the 50 tickets to read. The owner labels WITHOUT looking
at the model's records. Agreement with the model is computed afterwards from the id map on the cluster.

Usage: python make_pilot_sheet.py TICKETS.json [--n 50] [--seed 7]
"""
import csv
import os
import random
import sys

import mine_tickets as m

path = sys.argv[1]
n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 50
seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 7
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_v2")
kept = []
for i, t in enumerate(m.read_tickets(path), 1):
    text = m.ticket_text(t, 250000)
    if m.KEYWORDS.search(text):
        kept.append((m.ticket_id(t, i), text))
random.Random(seed).shuffle(kept)
pick = kept[:n]
with open(os.path.join(out, "pilot50_owner_labels.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["nr", "ticket_id", "is_problem (y/n)", "os_level_cause (y/n/unsure)", "mechanism in a few words", "note"])
    for k, (tid, _) in enumerate(pick, 1):
        w.writerow([k, tid, "", "", "", ""])
with open(os.path.join(out, "pilot50_tickets_LOCAL.txt"), "w", encoding="utf-8") as f:
    for k, (tid, text) in enumerate(pick, 1):
        f.write("=" * 100 + "\n[%d] %s\n" % (k, tid) + "=" * 100 + "\n" + text + "\n\n")
print("kept tickets: %d; sampled: %d (seed %d); two files written to %s" % (len(kept), len(pick), seed, out))
