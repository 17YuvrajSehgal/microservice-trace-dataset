# 0122 · deviation · T0.1: stuck_call Node re-collected after a recipe fix instead of skipped (method step 3)

- **type:** deviation
- **date:** 2026-12-11T22:47-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.1
- **engine:** 0.7.0

Run 1 of stuck_call/node failed (requests 400 -> 400). Measured on the VM: Ubuntu's libuv 1.48 opens a FIFO through io_uring and returns in 2 ms, so no worker blocked. Recipe changed to UV_USE_IO_URING=0 for Node in both stuck_call settings (commit 172ffbf) and the Node runs collected again under the same run ids. The failed run is kept in Trillium provenance/v4-batch5/vmB/failed_runs. Catalog rows carry a caveat; the 2026-12-12 amendment in fault_catalog.md lists it.

**Why:** The method says skip a language whose run 1 fails; the cause was a runtime library detail of the VM, not the mechanism, and a fix was measured; skipping would have dropped Node from a problem every other language has.

**Evidence:** research-docs/RUNLOG.md rows of 12-12; Blueprint/eval/t0_1/CALIBRATION.md
