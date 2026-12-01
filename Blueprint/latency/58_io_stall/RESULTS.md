# Blueprint 58 results (tool only, 01-12-2026)

Tested on Trillium on its own v4 runs (the controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), and in the sweep of all 895 runs (v2, v3 and v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the fault slice as the baseline): quiet on every own run.

| run | `io_freeze.py` |
|---|---|
| c fault__r1 | A DISK WRITER IS FROZEN: iostall_c (pid 1227870) waited 1 s or more in 3 writes or syncs (longest 2.04 s); in the baseline its longest was 15.2 ms and it sent 200 requests a second to the disk |
| c fault__r2 | A DISK WRITER IS FROZEN: iostall_c (pid 1240198) waited 1 s or more in 3 writes or syncs (longest 2.04 s); in the baseline its longest was 15.6 ms and it sent 200 requests a second to the disk |
| c fault__r3 | A DISK WRITER IS FROZEN: iostall_c (pid 1252505) waited 1 s or more in 3 writes or syncs (longest 2.04 s); in the baseline its longest was 11.5 ms and it sent 200 requests a second to the disk |
| c healthy__r1 | NO FROZEN WRITER (most: iostall_c (pid 1264738) 0 waits of 1 s+, longest 16 ms, 0 long ones before, 200 disk requests/s before; the bars are 2 writes or syncs of 1 s or more, none of 0.5 s in the baseline, by a process that sent 5 |
| go fault__r1 | A DISK WRITER IS FROZEN: iostall_go (pid 1276859) waited 1 s or more in 3 writes or syncs (longest 2.03 s); in the baseline its longest was 32.3 ms and it sent 193 requests a second to the disk |
| go fault__r2 | A DISK WRITER IS FROZEN: iostall_go (pid 1289141) waited 1 s or more in 3 writes or syncs (longest 2.03 s); in the baseline its longest was 5.9 ms and it sent 200 requests a second to the disk |
| go fault__r3 | A DISK WRITER IS FROZEN: iostall_go (pid 1301414) waited 1 s or more in 3 writes or syncs (longest 2.04 s); in the baseline its longest was 19.1 ms and it sent 199 requests a second to the disk |
| go healthy__r1 | NO FROZEN WRITER (most: iostall_go (pid 1313633) 0 waits of 1 s+, longest 22 ms, 0 long ones before, 200 disk requests/s before; the bars are 2 writes or syncs of 1 s or more, none of 0.5 s in the baseline, by a process that sent  |
| java fault__r1 | A DISK WRITER IS FROZEN: java (pid 1325751) waited 1 s or more in 3 writes or syncs (longest 2.04 s); in the baseline its longest was 15.1 ms and it sent 200 requests a second to the disk |
| java fault__r2 | A DISK WRITER IS FROZEN: java (pid 1338009) waited 1 s or more in 3 writes or syncs (longest 2.04 s); in the baseline its longest was 15.2 ms and it sent 200 requests a second to the disk |
| java fault__r3 | A DISK WRITER IS FROZEN: java (pid 1350290) waited 1 s or more in 3 writes or syncs (longest 2.06 s); in the baseline its longest was 15.2 ms and it sent 200 requests a second to the disk |
| java healthy__r1 | NO FROZEN WRITER (most: java (pid 1362517) 0 waits of 1 s+, longest 28 ms, 0 long ones before, 200 disk requests/s before; the bars are 2 writes or syncs of 1 s or more, none of 0.5 s in the baseline, by a process that sent 5+ req |
| node fault__r1 | A DISK WRITER IS FROZEN: node (pid 1423742) waited 1 s or more in 3 writes or syncs (longest 2.04 s); in the baseline its longest was 13.5 ms and it sent 200 requests a second to the disk |
| node fault__r2 | A DISK WRITER IS FROZEN: node (pid 1436020) waited 1 s or more in 3 writes or syncs (longest 2.03 s); in the baseline its longest was 7.1 ms and it sent 200 requests a second to the disk |
| node fault__r3 | A DISK WRITER IS FROZEN: node (pid 1448325) waited 1 s or more in 3 writes or syncs (longest 2.03 s); in the baseline its longest was 15.1 ms and it sent 200 requests a second to the disk |
| node healthy__r1 | NO FROZEN WRITER (most: node (pid 1460643) 0 waits of 1 s+, longest 18 ms, 0 long ones before, 200 disk requests/s before; the bars are 2 writes or syncs of 1 s or more, none of 0.5 s in the baseline, by a process that sent 5+ req |
| python fault__r1 | A DISK WRITER IS FROZEN: python3 (pid 1374681) waited 1 s or more in 3 writes or syncs (longest 2.03 s); in the baseline its longest was 15.9 ms and it sent 200 requests a second to the disk |
| python fault__r2 | A DISK WRITER IS FROZEN: python3 (pid 1387097) waited 1 s or more in 3 writes or syncs (longest 2.03 s); in the baseline its longest was 6.3 ms and it sent 200 requests a second to the disk |
| python fault__r3 | A DISK WRITER IS FROZEN: python3 (pid 1399397) waited 1 s or more in 3 writes or syncs (longest 2.04 s); in the baseline its longest was 32.6 ms and it sent 200 requests a second to the disk |
| python healthy__r1 | NO FROZEN WRITER (most: python3 (pid 1411698) 0 waits of 1 s+, longest 4 ms, 0 long ones before, 200 disk requests/s before; the bars are 2 writes or syncs of 1 s or more, none of 0.5 s in the baseline, by a process that sent 5+ r |

## On all 895 runs

0 false alarms on the other runs; healthy twins quiet.

## Lookalikes

- A slow reader (blueprint 44): socket writes also block for seconds, but that process sends nothing to the disk.
- An fsync storm (blueprint 57): many syncs, each short.
- Host disk saturation: writes slower, not frozen for seconds.

The bars, and every change made to them after a test, are in the header of the tool (`tools/io_freeze.py`); the reasons for each change are in `Blueprint/latency/sweeps/results/FIXES.md`.
