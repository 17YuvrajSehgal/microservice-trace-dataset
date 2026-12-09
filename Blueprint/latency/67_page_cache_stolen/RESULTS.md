# Blueprint 67 results (tool only, 10-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), on the other 9 new problems' runs, and in the sweep of all 1079 runs (v2, v3, v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the suspect slice as the baseline): quiet on 20 of 20. Other new runs that fired: 0 of 164.

**Sweep of all 1079 runs:** own fault runs 15/15 there, healthy twins fired 0, **other runs fired 0 of 1059**.

| run | `cache_steal.py` |
|---|---|
| c fault__r1 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: svc_c (pid 732393) now reads 19.5 MB/s from disk (0.00 before) and reclaimed 799 times itself, while sh (pid 738829) reclaimed 10435 times in its memory group (0 before) |
| c fault__r2 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: svc_c (pid 745532) now reads 20.3 MB/s from disk (0.00 before) and reclaimed 680 times itself, while sh (pid 751848) reclaimed 11339 times in its memory group (0 before) |
| c fault__r3 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: svc_c (pid 758525) now reads 20.0 MB/s from disk (0.00 before) and reclaimed 762 times itself, while sh (pid 764886) reclaimed 10586 times in its memory group (0 before) |
| go fault__r1 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: svc_go (pid 785480) now reads 19.1 MB/s from disk (0.00 before) and reclaimed 801 times itself, while sh (pid 791848) reclaimed 10586 times in its memory group (0 before) |
| go fault__r2 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: svc_go (pid 798564) now reads 19.4 MB/s from disk (0.00 before) and reclaimed 896 times itself, while sh (pid 804959) reclaimed 10945 times in its memory group (0 before) |
| go fault__r3 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: svc_go (pid 811715) now reads 19.7 MB/s from disk (0.00 before) and reclaimed 604 times itself, while sh (pid 818332) reclaimed 10388 times in its memory group (0 before) |
| java fault__r1 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: Thread-1 (pid 1301135) now reads 19.8 MB/s from disk (0.00 before) and reclaimed 452 times itself, while sh (pid 1307496) reclaimed 10929 times in its memory group (0 before) |
| java fault__r2 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: client (pid 1314139) now reads 19.8 MB/s from disk (0.00 before) and reclaimed 483 times itself, while sh (pid 1321054) reclaimed 10653 times in its memory group (0 before) |
| java fault__r3 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: java (pid 1327701) now reads 18.3 MB/s from disk (0.00 before) and reclaimed 700 times itself, while sh (pid 1334044) reclaimed 11501 times in its memory group (0 before) |
| node fault__r1 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: node (pid 905717) now reads 18.7 MB/s from disk (0.00 before) and reclaimed 471 times itself, while sh (pid 912229) reclaimed 11164 times in its memory group (0 before) |
| node fault__r2 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: node (pid 918681) now reads 18.6 MB/s from disk (0.00 before) and reclaimed 436 times itself, while sh (pid 925029) reclaimed 11106 times in its memory group (0 before) |
| node fault__r3 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: node (pid 931425) now reads 18.6 MB/s from disk (0.00 before) and reclaimed 422 times itself, while sh (pid 937750) reclaimed 11184 times in its memory group (0 before) |
| python fault__r1 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: python3 (pid 851436) now reads 20.1 MB/s from disk (0.00 before) and reclaimed 875 times itself, while sh (pid 858012) reclaimed 10878 times in its memory group (0 before) |
| python fault__r2 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: python3 (pid 865055) now reads 19.5 MB/s from disk (0.00 before) and reclaimed 734 times itself, while sh (pid 871414) reclaimed 10818 times in its memory group (0 before) |
| python fault__r3 | A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: python3 (pid 879120) now reads 19.7 MB/s from disk (0.00 before) and reclaimed 731 times itself, while sh (pid 885471) reclaimed 10792 times in its memory group (0 before) |
| c healthy__r1 | NO NEIGHBOUR PUSHING A CACHE OUT (the bars: a process alive before reading 10x more and 1.0 MB/s+ from disk, while another does 100+ memcg reclaims and it does under 10% of that itself) |
| go healthy__r1 | NO NEIGHBOUR PUSHING A CACHE OUT (the bars: a process alive before reading 10x more and 1.0 MB/s+ from disk, while another does 100+ memcg reclaims and it does under 10% of that itself) |
| java healthy__r1 | NO NEIGHBOUR PUSHING A CACHE OUT (the bars: a process alive before reading 10x more and 1.0 MB/s+ from disk, while another does 100+ memcg reclaims and it does under 10% of that itself) |
| node healthy__r1 | NO NEIGHBOUR PUSHING A CACHE OUT (the bars: a process alive before reading 10x more and 1.0 MB/s+ from disk, while another does 100+ memcg reclaims and it does under 10% of that itself) |
| python healthy__r1 | NO NEIGHBOUR PUSHING A CACHE OUT (the bars: a process alive before reading 10x more and 1.0 MB/s+ from disk, while another does 100+ memcg reclaims and it does under 10% of that itself) |
