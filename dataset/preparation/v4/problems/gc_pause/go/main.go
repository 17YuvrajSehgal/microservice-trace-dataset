// gc_pause (Go, run with GOMEMLIMIT=200MiB GOGC=off). See ../problem.sh.
// Go's collector is concurrent: its stop-the-world phases are short, but near the memory limit
// it runs all the time and takes CPU from the program (and its assists slow every allocation).
package main

import (
	"fmt"
	"os"
	"strconv"
	"sync/atomic"
	"time"
)

var sink []byte

func main() {
	flag := os.Getenv("V4_FLAG")
	if flag == "" {
		flag = "/dev/shm/v4_fault"
	}
	target, _ := strconv.Atoi(os.Getenv("LIVE_MB_go"))
	if target == 0 {
		target = 150
	}
	var tickMax int64
	go func() { // wants to run every 10 ms; measures how late it is
		next := time.Now()
		for {
			next = next.Add(10 * time.Millisecond)
			time.Sleep(time.Until(next))
			late := int64(time.Since(next))
			for {
				x := atomic.LoadInt64(&tickMax)
				if late <= x || atomic.CompareAndSwapInt64(&tickMax, x, late) {
					break
				}
			}
			if late > int64(10*time.Millisecond) {
				next = time.Now()
			}
		}
	}()
	var live [][]byte
	report := time.Now().Add(time.Second)
	for i := 0; ; i++ {
		for k := 0; k < 16; k++ {
			sink = make([]byte, 4096) // 64 KB of garbage per ms
		}
		if i%100 == 0 {
			_, err := os.Stat(flag)
			fault := err == nil
			for k := 0; fault && k < 10 && len(live) < target; k++ {
				b := make([]byte, 1<<20)
				for j := range b {
					b[j] = 1
				}
				live = append(live, b)
			}
			for k := 0; fault && len(live) >= target && k < 10; k++ { // the live set keeps changing
				b := make([]byte, 1<<20)
				for j := range b {
					b[j] = 1
				}
				live[(i/100+k*7)%len(live)] = b
			}
			if !fault && len(live) > 0 {
				live = nil
			}
		}
		if time.Now().After(report) {
			fmt.Printf("stats pause_max_ms=%.3f live_mb=%d\n", float64(atomic.SwapInt64(&tickMax, 0))/1e6, len(live))
			report = report.Add(time.Second)
		}
		time.Sleep(time.Millisecond)
	}
}
