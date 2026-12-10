// fsync_storm (Go). See ../problem.sh.
package main

import (
	"bytes"
	"fmt"
	"os"
	"sort"
	"syscall"
	"time"
)

func main() {
	flag := os.Getenv("V4_FLAG")
	if flag == "" {
		flag = "/dev/shm/v4_fault"
	}
	f, err := os.OpenFile("/mnt/v4io/go.log", os.O_WRONLY|os.O_CREATE|os.O_APPEND, 0644)
	if err != nil {
		fmt.Println("open:", err)
		os.Exit(1)
	}
	rec := append(bytes.Repeat([]byte("r"), 255), '\n')
	var lat []float64
	fsyncs, fault := 0, 0
	next := time.Now()
	lastSync, report := next, next.Add(time.Second)
	for {
		t0 := time.Now()
		f.Write(rec)
		if fault == 1 || t0.Sub(lastSync) >= time.Second {
			syscall.Fdatasync(int(f.Fd()))
			fsyncs++
			lastSync = t0
		}
		lat = append(lat, float64(time.Since(t0))/1e6)
		if time.Now().After(report) {
			sort.Float64s(lat)
			p99 := 0.0
			if len(lat) > 0 {
				p99 = lat[len(lat)*99/100]
			}
			fmt.Printf("stats writes=%d fsyncs=%d write_p99_ms=%.3f fault=%d\n", len(lat), fsyncs, p99, fault)
			lat, fsyncs = lat[:0], 0
			report = report.Add(time.Second)
			if time.Now().After(report) {
				report = time.Now().Add(time.Second)
			}
			fault = 0
			if _, err := os.Stat(flag); err == nil {
				fault = 1
			}
		}
		next = next.Add(2 * time.Millisecond)
		if d := time.Until(next); d > 0 {
			time.Sleep(d)
		} else {
			next = time.Now()
		}
	}
}
