// svc (Go, a goroutine per connection). See ../README.md.
// The listener is made with syscall so the backlog can be set (net.Listen always uses somaxconn).
package main

import (
	"bufio"
	"fmt"
	"io"
	"math/rand"
	"net"
	"os"
	"runtime"
	"sort"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"syscall"
	"time"
)

var mode atomic.Value
var reqs, errs, calls, accepted, openConns, nth int64
var latMu sync.Mutex
var lat []float64
var big = make([]byte, 1<<20)
var leaked []*os.File
var readFile *os.File
var readSize int64
var workUs = 100

func env(k string, d int) int {
	if v, err := strconv.Atoi(os.Getenv(k)); err == nil {
		return v
	}
	return d
}

func spin(d time.Duration) {
	t0 := time.Now()
	for time.Since(t0) < d {
	}
}

func work() {
	atomic.AddInt64(&calls, 1)
	spin(time.Duration(workUs) * time.Microsecond)
	if readFile != nil {
		b := make([]byte, 65536)
		readFile.ReadAt(b, rand.Int63n(readSize/65536)*65536)
	}
	switch mode.Load().(string) {
	case "spin_loop":
		spin(2 * time.Millisecond)
	case "fd_leak":
		if atomic.AddInt64(&nth, 1)%10 == 0 {
			if f, err := os.Open("/etc/passwd"); err == nil {
				latMu.Lock()
				leaked = append(leaked, f)
				latMu.Unlock()
			}
		}
	case "zombie_procs":
		if atomic.AddInt64(&nth, 1)%10 == 0 {
			os.StartProcess("/bin/true", []string{"true"}, &os.ProcAttr{}) // never waited for
		}
	case "thread_leak":
		if atomic.AddInt64(&nth, 1)%10 == 0 {
			go func() { runtime.LockOSThread(); select {} }()
		}
	case "slow_server":
		time.Sleep(30 * time.Millisecond)
	}
}

func conn(c net.Conn) {
	atomic.AddInt64(&openConns, 1)
	defer atomic.AddInt64(&openConns, -1)
	defer c.Close()
	r := bufio.NewReader(c)
	for {
		line, err := r.ReadString('\n')
		if err != nil {
			return
		}
		if strings.HasPrefix(line, "R") {
			n, _ := strconv.Atoi(strings.TrimSpace(line[1:]))
			if n <= 0 || n > len(big) {
				n = 1024
			}
			work()
			if _, err := c.Write(big[:n]); err != nil {
				return
			}
		} else if strings.HasPrefix(line, "GET") {
			if _, err := c.Write(big); err != nil {
				return
			}
		}
	}
}

func listen(port, backlog int) net.Listener {
	fd, err := syscall.Socket(syscall.AF_INET, syscall.SOCK_STREAM, 0)
	if err == nil {
		syscall.SetsockoptInt(fd, syscall.SOL_SOCKET, syscall.SO_REUSEADDR, 1)
		err = syscall.Bind(fd, &syscall.SockaddrInet4{Port: port})
	}
	if err == nil {
		err = syscall.Listen(fd, backlog)
	}
	if err != nil {
		fmt.Println("listen:", err)
		os.Exit(1)
	}
	ln, err := net.FileListener(os.NewFile(uintptr(fd), "listener"))
	if err != nil {
		fmt.Println("listen:", err)
		os.Exit(1)
	}
	return ln
}

func client(port int, churn, retry bool) {
	var c net.Conn
	buf := make([]byte, 1024)
	timeout := 3 * time.Second
	if retry {
		timeout = 20 * time.Millisecond
	}
	one := func() bool {
		if c == nil {
			var err error
			if c, err = net.DialTimeout("tcp", "127.0.0.1:"+strconv.Itoa(port), 3*time.Second); err != nil {
				c = nil
				return false
			}
		}
		c.SetDeadline(time.Now().Add(timeout))
		if _, err := c.Write([]byte("R 1024\n")); err == nil {
			if _, err := io.ReadFull(c, buf); err == nil {
				return true
			}
		}
		c.Close()
		c = nil
		return false
	}
	next := time.Now()
	for {
		next = next.Add(10 * time.Millisecond)
		if d := time.Until(next); d > 0 {
			time.Sleep(d)
		} else {
			next = time.Now()
		}
		t0 := time.Now()
		ok := false
		tries := 1
		if retry {
			tries = 4
		}
		for i := 0; i < tries && !ok; i++ {
			ok = one()
		}
		if (churn || mode.Load().(string) == "conn_churn") && c != nil {
			c.Close()
			c = nil
		}
		if !ok {
			atomic.AddInt64(&errs, 1)
			continue
		}
		atomic.AddInt64(&reqs, 1)
		latMu.Lock()
		lat = append(lat, float64(time.Since(t0))/1e6)
		latMu.Unlock()
	}
}

func main() {
	flag := os.Getenv("V4_FLAG")
	if flag == "" {
		flag = "/dev/shm/v4_fault"
	}
	port := env("V4_PORT", 9100)
	workUs = env("V4_WORK_US", 100)
	mode.Store("")
	if p := os.Getenv("V4_READ_FILE"); p != "" {
		if f, err := os.Open(p); err == nil {
			readFile = f
			readSize, _ = f.Seek(0, io.SeekEnd)
		}
	}
	ln := listen(port, env("V4_BACKLOG", 128))
	go func() {
		for {
			c, err := ln.Accept()
			if err != nil {
				continue
			}
			atomic.AddInt64(&accepted, 1)
			if mode.Load().(string) == "slow_accept" {
				time.Sleep(20 * time.Millisecond)
			}
			go conn(c)
		}
	}()
	time.Sleep(300 * time.Millisecond)
	for i := 0; i < 4; i++ {
		go client(port, env("V4_CHURN", 0) == 1, env("V4_RETRY", 0) == 1)
	}
	for tick := 1; ; tick++ {
		time.Sleep(100 * time.Millisecond)
		w := ""
		if b, err := os.ReadFile(flag); err == nil {
			w = strings.TrimSpace(string(b))
		}
		mode.Store(w)
		if tick%10 != 0 {
			continue
		}
		latMu.Lock()
		sort.Float64s(lat)
		p99 := 0.0
		if len(lat) > 0 {
			p99 = lat[len(lat)*99/100]
		}
		lat = lat[:0]
		latMu.Unlock()
		r, c, e := atomic.SwapInt64(&reqs, 0), atomic.SwapInt64(&calls, 0), atomic.SwapInt64(&errs, 0)
		cpr := 0.0
		if r+e > 0 {
			cpr = float64(c) / float64(r+e)
		}
		fmt.Printf("stats reqs=%d p99_ms=%.3f errs=%d calls=%d calls_per_req=%.2f accepted=%d open_conns=%d\n",
			r, p99, e, c, cpr, atomic.SwapInt64(&accepted, 0), atomic.LoadInt64(&openConns))
	}
}
