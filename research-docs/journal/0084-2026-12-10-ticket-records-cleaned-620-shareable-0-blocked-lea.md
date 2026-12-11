# 0084 · result · Ticket records cleaned: 620 shareable, 0 blocked; leak check extended

- **type:** result
- **date:** 2026-12-10T23:53-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.0
- **engine:** 0.7.0

The first shareable file contained items the check had missed (found by reading it). Added rules for nine more kinds of identifying text, an allowed list of public technical names taken from real records, and a mechanical clean-up mode (--sanitize, no model) that replaces flagged items by generic words in both output files. With the owner's permission the blocked records were inspected on Trillium to tell public names from internal ones; nothing read was written to any file in the repository. Nine copied sentences were rewritten by hand. Result: 620 shareable records, 0 blocked, all passing the current check; 4% of list items dropped as copied text. Limit: an internal name written as an ordinary lower-case word cannot be found by shape. The older laptop output (out/, first run with the weaker check) and the Trillium backups still hold uncleaned text; all are outside git.

**Evidence:** Blueprint/ticket-mining/mine_tickets.py; research-docs/docs/t0_0-ticket-findings.md
