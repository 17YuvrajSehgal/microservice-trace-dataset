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
	"os/exec"
	"path/filepath"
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
var reqs, errs, calls, accepted, openConns, nth, opens, ferrs, tmpn int64
var host = "127.0.0.1" // V4_HOST: looked up on every new connection (batch 4: wrong_dns)
var tmpDir string      // V4_TMP_DIR: every 10th request makes and removes a small file (batch 4: inode_full)
var files []string     // file_scan: /usr/share/doc/*/copyright, in name order
var latMu sync.Mutex
var lat []float64
var big = make([]byte, 1<<20)
var leaked []*os.File
var readFile *os.File
var readSize int64
var workUs = 100

// batch 5: each one is off unless its setting is given
var sleepMs int                  // V4_SERVER_SLEEP_MS: the server sleeps this long in every request
var stuck, fifo, lockFile string // V4_STUCK (fifo|child), V4_FIFO, V4_LOCK_FILE
var sem bool                     // V4_SEM=1: every 10th request makes a semaphore set
var semn, lockWaits, semErrs int64
var watchDir string // T0.8 J6: V4_WATCH_DIR - every 10th request an inotify watch on a new empty file, removed unless inotify_leak
var inoFd = -1
var watchn, watchErrs int64
var touchBytes int  // T0.8 J3/J1/J4: V4_TOUCH_KB - per request, map, touch and unmap that much anonymous memory
var workset []byte  // V4_WORKSET_MB - anonymous memory mapped and touched once at start, held
var udpLost int64      // T0.8 J7: datagrams missing in the numbered UDP stream (V4_UDP=1)
var udpConn *net.UDPConn
var cacheKeys int     // T0.8 E4: V4_CACHE_KEYS - a client cache in front of the server; word cache_flush empties it every 5 s
var cache []int32
var logFile *os.File  // T0.8 C6: V4_LOG_FILE - one O_SYNC log line per request
var readDrop bool     // C8: V4_READ_DROP=1 - drop the read pages after each read
var readErrs int64
var flockFile string // T0.8 J9: V4_FLOCK_FILE - flock(LOCK_EX) around each request; word flock_hold sleeps 5 ms inside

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
		o := rand.Int63n(readSize/65536) * 65536
		if _, err := readFile.ReadAt(b, o); err != nil {
			atomic.AddInt64(&readErrs, 1)
		}
		if readDrop { // posix_fadvise(POSIX_FADV_DONTNEED = 4)
			syscall.Syscall6(syscall.SYS_FADVISE64, readFile.Fd(), uintptr(o), 65536, 4, 0, 0)
		}
	}
	if logFile != nil {
		if _, err := logFile.WriteString(fmt.Sprintf("req %d served\n", atomic.LoadInt64(&calls))); err != nil {
			atomic.AddInt64(&ferrs, 1)
		}
	}
	if tmpDir != "" {
		if n := atomic.AddInt64(&tmpn, 1) - 1; n%10 == 0 {
			p := filepath.Join(tmpDir, fmt.Sprintf("svc_%d_%d.tmp", os.Getpid(), n))
			if f, err := os.OpenFile(p, os.O_WRONLY|os.O_CREATE|os.O_TRUNC, 0644); err != nil {
				atomic.AddInt64(&ferrs, 1)
			} else {
				if _, err := f.Write([]byte("0123456789abcdef")); err != nil {
					atomic.AddInt64(&ferrs, 1)
				}
				f.Close()
				os.Remove(p)
			}
		}
	}
	switch mode.Load().(string) {
	case "file_scan":
		if len(files) > 0 {
			if f, err := os.Open(files[(atomic.AddInt64(&nth, 1)-1)%int64(len(files))]); err == nil {
				b := make([]byte, 4096)
				f.Read(b)
				f.Close()
			}
			atomic.AddInt64(&opens, 1)
		}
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
	if sem && atomic.AddInt64(&semn, 1)%10 == 0 {
		// semget(IPC_PRIVATE, 1, IPC_CREAT|0600); sem_leak keeps the set, otherwise semctl(id, 0, IPC_RMID)
		if id, _, e := syscall.Syscall(syscall.SYS_SEMGET, 0, 1, 01000|0600); e != 0 {
			atomic.AddInt64(&semErrs, 1)
		} else if mode.Load().(string) != "sem_leak" {
			syscall.Syscall(syscall.SYS_SEMCTL, id, 0, 0)
		}
	}
	if touchBytes > 0 {
		if b, err := syscall.Mmap(-1, 0, touchBytes, syscall.PROT_READ|syscall.PROT_WRITE, syscall.MAP_PRIVATE|syscall.MAP_ANON); err == nil {
			for i := 0; i < len(b); i += 4096 {
				b[i] = 1
			}
			syscall.Munmap(b)
		}
	}
	if inoFd >= 0 {
		if n := atomic.AddInt64(&watchn, 1) - 1; n%10 == 0 {
			p := fmt.Sprintf("%s/w_%d_%d", watchDir, os.Getpid(), n)
			os.WriteFile(p, nil, 0644)
			if wd, err := syscall.InotifyAddWatch(inoFd, p, syscall.IN_MODIFY); err != nil {
				atomic.AddInt64(&watchErrs, 1)
				os.Remove(p)
			} else if mode.Load().(string) != "inotify_leak" {
				syscall.InotifyRmWatch(inoFd, uint32(wd))
				os.Remove(p)
			}
		}
	}
	if sleepMs > 0 {
		time.Sleep(time.Duration(sleepMs) * time.Millisecond)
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

func client(w, port int, churn, retry bool) {
	var c net.Conn
	buf := make([]byte, 1024)
	base := 3 * time.Second
	if retry {
		base = 20 * time.Millisecond
	}
	timeout := base
	wasStuck := false // stuck_call: block once per time the word is switched on
	lock := lockFile + "." + strconv.Itoa(w)
	flk := -1
	if flockFile != "" { // J9: one open file per worker
		if fd, err := syscall.Open(flockFile, syscall.O_RDWR|syscall.O_CREAT, 0644); err == nil {
			flk = fd
		}
	}
	one := func(to int) bool {
		if c == nil {
			var err error
			if c, err = net.DialTimeout("tcp", net.JoinHostPort(host, strconv.Itoa(to)), 3*time.Second); err != nil {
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
		if mode.Load().(string) != "stuck_call" {
			wasStuck = false
		} else if !wasStuck && stuck != "" {
			wasStuck = true
			if stuck == "fifo" { // syscall.Open, not os.Open: the worker must sit in the open() call itself
				fd, err := syscall.Open(fifo, syscall.O_RDONLY, 0)
				for err == syscall.EINTR {
					fd, err = syscall.Open(fifo, syscall.O_RDONLY, 0)
				}
				if err == nil {
					syscall.Close(fd)
				}
			} else if stuck == "child" {
				exec.Command("sleep", "1000000").Run()
			}
		}
		ck := -1
		if cacheKeys > 0 { // E4: a cache hit never reaches the server
			ck = rand.Intn(cacheKeys)
			if atomic.LoadInt32(&cache[ck]) == 1 {
				atomic.AddInt64(&reqs, 1)
				continue
			}
		}
		for lockFile != "" { // stale_lock: a lock file left by someone else is waited for, for ever
			fd, err := syscall.Open(lock, syscall.O_WRONLY|syscall.O_CREAT|syscall.O_EXCL, 0644)
			if err == nil {
				syscall.Close(fd)
			}
			if err != syscall.EEXIST {
				break
			}
			atomic.AddInt64(&lockWaits, 1)
			time.Sleep(10 * time.Millisecond)
		}
		if flk >= 0 {
			syscall.Flock(flk, syscall.LOCK_EX)
			if mode.Load().(string) == "flock_hold" {
				time.Sleep(5 * time.Millisecond)
			}
		}
		t0 := time.Now()
		ok := false
		// bad_port: a client set to the wrong port drops its connection and dials one where nothing listens
		to := port
		if mode.Load().(string) == "bad_port" {
			to = port + 1
			if c != nil {
				c.Close()
				c = nil
			}
		}
		tries := 1
		if retry {
			tries = 4
		}
		timeout = base
		if mode.Load().(string) == "short_timeout" { // 5 ms and one attempt, also with V4_RETRY
			timeout, tries = 5*time.Millisecond, 1
		}
		for i := 0; i < tries && !ok; i++ {
			ok = one(to)
		}
		if lockFile != "" {
			os.Remove(lock)
		}
		if flk >= 0 {
			syscall.Flock(flk, syscall.LOCK_UN)
		}
		if (churn || mode.Load().(string) == "conn_churn") && c != nil {
			c.Close()
			c = nil
		}
		if !ok {
			atomic.AddInt64(&errs, 1)
			continue
		}
		if ck >= 0 {
			atomic.StoreInt32(&cache[ck], 1)
		}
		atomic.AddInt64(&reqs, 1)
		latMu.Lock()
		lat = append(lat, float64(time.Since(t0))/1e6)
		latMu.Unlock()
	}
}

func main() {
	tStart := time.Now() // T0.8 B6: this copy's start, for reexec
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
	if h := os.Getenv("V4_HOST"); h != "" {
		host = h
	}
	tmpDir = os.Getenv("V4_TMP_DIR")
	sleepMs, sem = env("V4_SERVER_SLEEP_MS", 0), env("V4_SEM", 0) == 1
	stuck, lockFile = os.Getenv("V4_STUCK"), os.Getenv("V4_LOCK_FILE")
	touchBytes = env("V4_TOUCH_KB", 0) << 10
	flockFile = os.Getenv("V4_FLOCK_FILE")
	if p := os.Getenv("V4_LOG_FILE"); p != "" {
		if f, err := os.OpenFile(p, os.O_WRONLY|os.O_APPEND|os.O_CREATE|syscall.O_SYNC, 0644); err == nil {
			logFile = f
		}
	}
	readDrop = env("V4_READ_DROP", 0) == 1
	if cacheKeys = env("V4_CACHE_KEYS", 0); cacheKeys > 0 {
		cache = make([]int32, cacheKeys)
	}
	if mb := env("V4_WORKSET_MB", 0); mb > 0 {
		if ws, err := syscall.Mmap(-1, 0, mb<<20, syscall.PROT_READ|syscall.PROT_WRITE, syscall.MAP_PRIVATE|syscall.MAP_ANON); err == nil {
			for i := 0; i < len(ws); i += 4096 {
				ws[i] = 1
			}
			workset = ws
		}
	}
	if watchDir = os.Getenv("V4_WATCH_DIR"); watchDir != "" {
		if fd, err := syscall.InotifyInit1(syscall.IN_NONBLOCK | syscall.IN_CLOEXEC); err == nil {
			inoFd = fd
		}
	}
	if fifo = os.Getenv("V4_FIFO"); fifo == "" {
		fifo = "/dev/shm/v4_fifo"
	}
	if ents, err := os.ReadDir("/usr/share/doc"); err == nil { // ReadDir returns name order
		for _, e := range ents {
			p := filepath.Join("/usr/share/doc", e.Name(), "copyright")
			if f, err := os.Open(p); err == nil {
				f.Close()
				files = append(files, p)
			}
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
	if env("V4_UDP", 0) == 1 { // J7: receiver on port+2 counts gaps; sender: 100 datagrams of 512 bytes every 50 ms
		if uc, err := net.ListenUDP("udp", &net.UDPAddr{IP: net.IPv4(127, 0, 0, 1), Port: port + 2}); err == nil {
			udpConn = uc
			go func() {
				b := make([]byte, 2048)
				expect := int64(-1)
				for {
					n, err := uc.Read(b)
					if err != nil || n < 4 {
						continue
					}
					s := int64(b[0]) | int64(b[1])<<8 | int64(b[2])<<16 | int64(b[3])<<24
					if expect >= 0 && s > expect {
						atomic.AddInt64(&udpLost, s-expect)
					}
					expect = s + 1
				}
			}()
			go func() {
				out, err := net.DialUDP("udp", nil, &net.UDPAddr{IP: net.IPv4(127, 0, 0, 1), Port: port + 2})
				if err != nil {
					return
				}
				b := make([]byte, 512)
				var seq uint32
				for {
					for i := 0; i < 100; i++ {
						b[0], b[1], b[2], b[3] = byte(seq), byte(seq>>8), byte(seq>>16), byte(seq>>24)
						out.Write(b)
						seq++
					}
					time.Sleep(50 * time.Millisecond)
				}
			}()
		}
	}
	go func() { // T0.8 B7: word neg_dentries - look up names that do not exist, each new (negative dentries)
		var st syscall.Stat_t
		pid := os.Getpid()
		for n := 0; ; {
			if mode.Load().(string) != "neg_dentries" {
				time.Sleep(100 * time.Millisecond)
				continue
			}
			syscall.Stat(fmt.Sprintf("/tmp/v4neg/n%d_%d", pid, n), &st)
			n++
		}
	}()
	go func() { // T0.8 J1: word mmap_churn - one OS thread maps, touches and unmaps 64 KB in a tight loop
		runtime.LockOSThread()
		for {
			if mode.Load().(string) != "mmap_churn" {
				time.Sleep(100 * time.Millisecond)
				continue
			}
			// 1 MB, every page touched (changed after the local pilot: 64 KB with one page made almost no contention)
			if b, err := syscall.Mmap(-1, 0, 1<<20, syscall.PROT_READ|syscall.PROT_WRITE, syscall.MAP_PRIVATE|syscall.MAP_ANON); err == nil {
				for i := 0; i < len(b); i += 4096 {
					b[i] = 1
				}
				syscall.Munmap(b)
			}
		}
	}()
	time.Sleep(300 * time.Millisecond)
	for i := 0; i < 4; i++ {
		go client(i, port, env("V4_CHURN", 0) == 1, env("V4_RETRY", 0) == 1)
	}
	smallOn := false
	var leak [][]byte // T0.8 B1: word slow_leak keeps 1 MB more every second
	lastFlush := time.Time{}
	for tick := 1; ; tick++ {
		time.Sleep(100 * time.Millisecond)
		w := ""
		if b, err := os.ReadFile(flag); err == nil {
			w = strings.TrimSpace(string(b))
		}
		mode.Store(w)
		// T0.8 B6: the word reexec - replace this process with a fresh copy every 15 s (same pid; Go's descriptors are
		// close-on-exec)
		if w == "reexec" && time.Since(tStart) >= 15*time.Second {
			syscall.Exec("/proc/self/exe", os.Args, os.Environ())
		}
		if cacheKeys > 0 && w == "cache_flush" && time.Since(lastFlush) >= 5*time.Second { // E4
			for i := range cache {
				atomic.StoreInt32(&cache[i], 0)
			}
			lastFlush = time.Now()
		}
		if udpConn != nil && (w == "small_rcvbuf") != smallOn { // J7: the receiver's buffer follows the word
			smallOn = w == "small_rcvbuf"
			if smallOn {
				udpConn.SetReadBuffer(4096)
			} else {
				udpConn.SetReadBuffer(106496)
			}
		}
		if tick%10 != 0 {
			continue
		}
		if w == "slow_leak" {
			b := make([]byte, 1<<20)
			for i := 0; i < len(b); i += 4096 {
				b[i] = 1
			}
			leak = append(leak, b)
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
		fmt.Printf("stats reqs=%d p99_ms=%.3f errs=%d calls=%d calls_per_req=%.2f accepted=%d open_conns=%d opens=%d file_errs=%d lock_waits=%d sem_errs=%d watch_errs=%d udp_lost=%d read_errs=%d\n",
			r, p99, e, c, cpr, atomic.SwapInt64(&accepted, 0), atomic.LoadInt64(&openConns),
			atomic.SwapInt64(&opens, 0), atomic.SwapInt64(&ferrs, 0), atomic.SwapInt64(&lockWaits, 0), atomic.SwapInt64(&semErrs, 0), atomic.SwapInt64(&watchErrs, 0), atomic.SwapInt64(&udpLost, 0), atomic.SwapInt64(&readErrs, 0))
	}
}
