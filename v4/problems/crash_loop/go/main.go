// crash_loop (Go): supervisor and worker in one program (V4_ROLE=worker). See ../problem.sh.
package main

import (
	"fmt"
	"os"
	"os/exec"
	"time"
)

func main() {
	flag := os.Getenv("V4_FLAG")
	if flag == "" {
		flag = "/dev/shm/v4_fault"
	}
	if os.Getenv("V4_ROLE") == "worker" {
		if _, err := os.Stat(flag); err == nil {
			fmt.Fprintf(os.Stderr, "worker %d: fatal: bad configuration, exiting\n", os.Getpid())
			os.Exit(1)
		}
		fmt.Printf("worker %d: up\n", os.Getpid())
		for { // the worker re-reads its configuration every 100 ms
			time.Sleep(100 * time.Millisecond)
			if _, err := os.Stat(flag); err == nil {
				fmt.Fprintf(os.Stderr, "worker %d: fatal: bad configuration after reload, exiting\n", os.Getpid())
				os.Exit(1)
			}
		}
	}
	cmd := os.Getenv("V4_CMD")
	if cmd == "" {
		cmd = "./crashloop_go"
	}
	exited := make(chan bool)
	restarts, up := 0, 0
	start := func() {
		c := exec.Command("/bin/sh", "-c", "exec "+cmd)
		c.Env = append(os.Environ(), "V4_ROLE=worker")
		c.Stdout, c.Stderr = os.Stdout, os.Stderr
		if c.Start() != nil {
			go func() { exited <- true }()
			return
		}
		up = 1
		go func() { c.Wait(); exited <- true }()
	}
	start()
	tick := time.NewTicker(time.Second)
	for {
		select {
		case <-exited:
			restarts++
			up = 0
			time.AfterFunc(100*time.Millisecond, start)
		case <-tick.C:
			fmt.Printf("stats restarts=%d worker_up=%d\n", restarts, up)
			restarts = 0
		}
	}
}
