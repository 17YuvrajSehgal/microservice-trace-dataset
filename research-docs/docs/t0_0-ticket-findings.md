# T0.0: what the partner's tickets contain (first reading, 10-12-2026; superseded in part)

Status: **a first reading by hand, not the scripted coverage table the task asks for.** Counts marked "about"
are from reading; exact counts come later from one script. Source: 384 shareable records (generic rewrites made by
a local model; the tickets themselves stay on Trillium). 236 more records are still blocked by the leak check and
were not read. Run details: `research-docs/RUNLOG.md`.

## The numbers

| Step | Count |
|---|---|
| Tickets in the file | 14,124 |
| Kept by the keyword filter | 2,105 |
| Mined (kept + 300 random dropped ones) | 2,405 |
| Not a performance or reliability problem | 1,784 |
| Problem records | 620 (384 shareable, 236 blocked) |

Where the 620 problems happened (model's label): build and CI infrastructure 465, internal tools 98, **product
software on a device 32**, lab or test system 25. Kernel-trace visible according to the model: 125.

Two limits:
- **This ticket set is about build infrastructure, not about the product.** Problems of line cards in the field
  are rare here (32 of 620, and most of those are upgrade or logic defects).
- **The keyword filter misses about half of the problems.** 15 of 300 random dropped tickets were problems (5%),
  which is about 600 more in the 12,019 dropped tickets.

## Family tables

Removed on 11-12-2026. The hand reading that stood here used looser matching and carried incident-level detail. The counted result, with its limits, is in `t0_0-problem-list.md`.

## Leak check: gaps found and closed (10-12-2026)

Reading the first shareable file showed items the automatic check had missed. New rules were added for each kind:
hardware part numbers, two-part release numbers, internal file names, long command-line options, plural
acronyms, build target names, host names, container image names and product numbers. Public technical names seen
in real records (exception classes, file-open flags, kernel and library functions, options of common tools) were
added to the allowed list so they are kept.

A mechanical clean-up (`mine_tickets.py --sanitize`, no model) then replaced every flagged item by a generic word
("a version", "a path", "an internal name") in both output files, and nine copied sentences were rewritten by hand.

| | Before | After |
|---|---|---|
| Shareable records | 384 (some with missed items) | **620** |
| Blocked records | 236 | 0 |

Cost of the clean-up: 161 of 4,262 list items (4%) were dropped because they were copied text; 14 records carry six
or more generic replacements and read less well. No record lost all its operating-system evidence.

Limit: the check finds names by their shape and by lists. An internal name written as an ordinary lower-case word
can still pass; a few such words were found by hand and removed. The file stays git-ignored and is not published.
