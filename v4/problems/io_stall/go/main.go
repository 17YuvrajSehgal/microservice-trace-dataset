// io_stall (Go): append 4 KB and fsync every 5 ms, reporting how long each write+fsync took.
// See ../problem.sh.
// V4_BUFFERED=1 (batch 4, writeback_throttle): 64 KB per write, no fsync, every 1 ms (about 64 MB/s of dirty pages),
// at positions cycling over 256 MB so the file stays that size. Unset: the io_stall/fsync behaviour above, unchanged.
package main

import (
	"fmt"
	"os"
	"time"
)

func main() {
	buffered := os.Getenv("V4_BUFFERED") == "1"
	flags := os.O_WRONLY | os.O_CREATE
	if !buffered {
		flags |= os.O_APPEND
	}
	f, err := os.OpenFile("/mnt/v4io/go.dat", flags, 0644)
	if err != nil {
		fmt.Println("open:", err)
		os.Exit(1)
	}
	size, step := 4096, 5*time.Millisecond
	if buffered {
		size, step = 65536, time.Millisecond
	}
	var pos int64
	buf := make([]byte, size)
	for i := range buf {
		buf[i] = 'x'
	}
	var ops int
	var sum, mx time.Duration
	next := time.Now()
	report := next.Add(time.Second)
	for {
		t0 := time.Now()
		if buffered {
			f.WriteAt(buf, pos)
			pos = (pos + int64(size)) % (256 << 20)
		} else {
			f.Write(buf)
			f.Sync()
		}
		d := time.Since(t0)
		ops++
		sum += d
		if d > mx {
			mx = d
		}
		if time.Now().After(report) {
			avg := 0.0
			if ops > 0 {
				avg = sum.Seconds() * 1e3 / float64(ops)
			}
			fmt.Printf("stats ops=%d op_avg_ms=%.3f op_max_ms=%.3f\n", ops, avg, mx.Seconds()*1e3)
			ops, sum, mx = 0, 0, 0
			report = report.Add(time.Second)
			if time.Now().After(report) {
				report = time.Now().Add(time.Second)
			}
		}
		next = next.Add(step)
		if time.Now().After(next) {
			next = time.Now()
		}
		time.Sleep(time.Until(next))
	}
}
