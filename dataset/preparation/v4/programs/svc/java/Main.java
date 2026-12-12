// svc (Java, a thread per connection). See ../README.md.
// No zombie_procs: the JVM waits for every child itself (its process reaper thread).
import java.io.*;
import java.net.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicLong;

public class Main {
    static volatile String mode = "";
    static final AtomicLong reqs = new AtomicLong(), errs = new AtomicLong(), calls = new AtomicLong(),
            accepted = new AtomicLong(), openConns = new AtomicLong(), nth = new AtomicLong(),
            opens = new AtomicLong(), ferrs = new AtomicLong(), tmpn = new AtomicLong(), lockWaits = new AtomicLong();
    static String host = "127.0.0.1", tmpDir;            // V4_HOST, V4_TMP_DIR (batch 4)
    static final List<String> files = new ArrayList<>(); // file_scan: /usr/share/doc/*/copyright
    static final List<Double> lat = new ArrayList<>();
    static final List<Object> leaked = Collections.synchronizedList(new ArrayList<>());
    static final byte[] big = new byte[1 << 20];
    static RandomAccessFile readFile;
    static long readSize;
    static int port, workUs, srvSleep;                   // V4_SERVER_SLEEP_MS (batch 5)
    static String stuck, fifo, lockFile;                 // V4_STUCK, V4_FIFO, V4_LOCK_FILE (batch 5)

    static int env(String k, int d) { try { return Integer.parseInt(System.getenv(k)); } catch (Exception e) { return d; } }
    static void spinUs(long us) { long t0 = System.nanoTime(); while (System.nanoTime() - t0 < us * 1000) { } }
    static void sleepMs(long ms) { try { Thread.sleep(ms); } catch (InterruptedException e) { } }

    static void work() throws IOException {
        calls.incrementAndGet();
        spinUs(workUs);
        if (readFile != null) {
            byte[] b = new byte[65536];
            synchronized (readFile) { readFile.seek((long) new Random().nextInt((int) (readSize / 65536)) * 65536); readFile.readFully(b); }
        }
        if (tmpDir != null) {                               // every 10th request: a small temp file, made and removed
            long n = tmpn.getAndIncrement();
            if (n % 10 == 0) {
                File f = new File(tmpDir, "svc_" + ProcessHandle.current().pid() + "_" + n + ".tmp");
                try (FileOutputStream o = new FileOutputStream(f)) { o.write("0123456789abcdef".getBytes()); }
                catch (IOException e) { ferrs.incrementAndGet(); }
                f.delete();
            }
        }
        switch (mode) {
            case "file_scan":
                if (!files.isEmpty()) {
                    try (FileInputStream f = new FileInputStream(files.get((int) (nth.getAndIncrement() % files.size())))) { f.read(new byte[4096]); }
                    catch (IOException e) { }
                    opens.incrementAndGet();
                }
                break;
            case "spin_loop": spinUs(2000); break;
            case "fd_leak": if (nth.getAndIncrement() % 10 == 0) leaked.add(new FileInputStream("/etc/passwd")); break;
            case "thread_leak":
                if (nth.getAndIncrement() % 10 == 0) { Thread t = new Thread(() -> sleepMs(Long.MAX_VALUE)); t.setDaemon(true); t.start(); }
                break;
            case "slow_server": sleepMs(30); break;
        }
        if (srvSleep > 0) sleepMs(srvSleep);
    }

    static void conn(Socket s) {
        openConns.incrementAndGet();
        try (s) {
            BufferedReader r = new BufferedReader(new InputStreamReader(s.getInputStream()));
            OutputStream o = s.getOutputStream();
            String line;
            while ((line = r.readLine()) != null) {
                if (line.startsWith("R")) {
                    int n = 1024;
                    try { n = Integer.parseInt(line.substring(1).trim()); } catch (Exception e) { }
                    if (n <= 0 || n > big.length) n = 1024;
                    work();
                    o.write(big, 0, n); o.flush();
                } else if (line.startsWith("GET")) { o.write(big); o.flush(); }
            }
        } catch (IOException e) {
        } finally { openConns.decrementAndGet(); }
    }

    static void client(boolean churn, boolean retry, int id) {
        Socket c = null;
        boolean stuckDone = false;                          // stuck_call: block once per time the word is switched on
        Path lock = lockFile == null ? null : Paths.get(lockFile + "." + id);
        byte[] buf = new byte[1024];
        long next = System.nanoTime();
        for (;;) {
            next += 10_000_000L;
            long d = next - System.nanoTime();
            if (d > 0) sleepMs(d / 1_000_000); else next = System.nanoTime();
            if (!mode.equals("stuck_call")) stuckDone = false;
            else if (!stuckDone && stuck != null) {
                stuckDone = true;
                try {
                    if (stuck.equals("fifo")) new FileInputStream(fifo).close();   // the open blocks until a writer appears
                    else if (stuck.equals("child")) new ProcessBuilder("sleep", "1000000").start().waitFor();
                } catch (Exception e) { }
            }
            while (lock != null) {                          // stale_lock: a lock file left behind is waited for, for ever
                try { Files.createFile(lock); break; }
                catch (FileAlreadyExistsException e) { lockWaits.incrementAndGet(); sleepMs(10); }
                catch (IOException e) { break; }
            }
            long t0 = System.nanoTime();
            boolean ok = false;
            // bad_port: a client set to the wrong port drops its connection and dials one where nothing listens
            boolean bad = mode.equals("bad_port"), shortT = mode.equals("short_timeout");
            if (bad && c != null) { try { c.close(); } catch (IOException x) { } c = null; }
            for (int i = 0; i < (retry && !shortT ? 4 : 1) && !ok; i++) {
                try {
                    if (c == null) { c = new Socket(); c.connect(new InetSocketAddress(host, bad ? port + 1 : port), 3000); }
                    c.setSoTimeout(shortT ? 5 : retry ? 20 : 3000);
                    c.getOutputStream().write("R 1024\n".getBytes());
                    new DataInputStream(c.getInputStream()).readFully(buf);
                    ok = true;
                } catch (IOException e) {
                    try { if (c != null) c.close(); } catch (IOException x) { }
                    c = null;
                }
            }
            if (lock != null) try { Files.deleteIfExists(lock); } catch (IOException x) { }
            if ((churn || mode.equals("conn_churn")) && c != null) { try { c.close(); } catch (IOException x) { } c = null; }
            if (!ok) { errs.incrementAndGet(); continue; }
            reqs.incrementAndGet();
            synchronized (lat) { lat.add((System.nanoTime() - t0) / 1e6); }
        }
    }

    // T0.8 J7: V4_UDP=1 - a numbered UDP stream to port+2 (100 datagrams of 512 bytes every 50 ms); the receiver
    // counts gaps (udp_lost); the word small_rcvbuf sets its buffer to 4 KB
    static final java.util.concurrent.atomic.AtomicLong udpLost = new java.util.concurrent.atomic.AtomicLong();
    static java.net.DatagramSocket udpRs;
    static void startUdp(int p) throws Exception {
        java.net.InetAddress lo = java.net.InetAddress.getByName("127.0.0.1");
        udpRs = new java.net.DatagramSocket(p, lo);
        Thread rx = new Thread(() -> {
            byte[] b = new byte[2048]; long expect = -1;
            for (;;) {
                try {
                    java.net.DatagramPacket pk = new java.net.DatagramPacket(b, b.length); udpRs.receive(pk);
                    if (pk.getLength() < 4) continue;
                    long s = (b[0] & 0xffL) | (b[1] & 0xffL) << 8 | (b[2] & 0xffL) << 16 | (b[3] & 0xffL) << 24;
                    if (expect >= 0 && s > expect) udpLost.addAndGet(s - expect);
                    expect = s + 1;
                } catch (IOException e) { }
            }
        }, "udp-rx");
        rx.setDaemon(true); rx.start();
        Thread tx = new Thread(() -> {
            try (java.net.DatagramSocket out = new java.net.DatagramSocket()) {
                byte[] b = new byte[512]; long seq = 0;
                for (;;) {
                    for (int i = 0; i < 100; i++, seq++) { b[0] = (byte) seq; b[1] = (byte) (seq >> 8); b[2] = (byte) (seq >> 16); b[3] = (byte) (seq >> 24); out.send(new java.net.DatagramPacket(b, b.length, lo, p)); }
                    sleepMs(50);
                }
            } catch (IOException e) { }
        }, "udp-tx");
        tx.setDaemon(true); tx.start();
    }

    public static void main(String[] args) throws Exception {
        String flag = System.getenv().getOrDefault("V4_FLAG", "/dev/shm/v4_fault");
        port = env("V4_PORT", 9100);
        workUs = env("V4_WORK_US", 100);
        srvSleep = env("V4_SERVER_SLEEP_MS", 0);
        stuck = System.getenv("V4_STUCK");
        fifo = System.getenv().getOrDefault("V4_FIFO", "/dev/shm/v4_fifo");
        String lf = System.getenv("V4_LOCK_FILE"); if (lf != null && !lf.isEmpty()) lockFile = lf;
        String rf = System.getenv("V4_READ_FILE");
        if (rf != null && !rf.isEmpty()) { readFile = new RandomAccessFile(rf, "r"); readSize = readFile.length(); }
        String h = System.getenv("V4_HOST"); if (h != null && !h.isEmpty()) host = h;
        String td = System.getenv("V4_TMP_DIR"); if (td != null && !td.isEmpty()) tmpDir = td;
        File[] docs = new File("/usr/share/doc").listFiles();
        if (docs != null) { Arrays.sort(docs); for (File d : docs) { File cp = new File(d, "copyright"); if (cp.canRead()) files.add(cp.getPath()); } }
        Arrays.fill(big, (byte) 'x');
        ServerSocket ss = new ServerSocket();
        ss.setReuseAddress(true);
        ss.bind(new InetSocketAddress(port), env("V4_BACKLOG", 128));
        Thread a = new Thread(() -> {
            for (;;) {
                try {
                    Socket s = ss.accept();
                    accepted.incrementAndGet();
                    if (mode.equals("slow_accept")) sleepMs(20);
                    Thread t = new Thread(() -> conn(s));
                    t.setDaemon(true);
                    t.start();
                } catch (IOException e) { }
            }
        }, "acceptor");
        a.setDaemon(true);
        a.start();
        if (env("V4_UDP", 0) == 1) startUdp(port + 2);
        boolean smallOn = false;
        sleepMs(300);
        boolean churn = env("V4_CHURN", 0) == 1, retry = env("V4_RETRY", 0) == 1;
        for (int i = 0; i < 4; i++) { int id = i; Thread t = new Thread(() -> client(churn, retry, id), "client"); t.setDaemon(true); t.start(); }
        for (int tick = 1;; tick++) {
            sleepMs(100);
            String w = "";
            try { w = Files.readString(Paths.get(flag)).trim(); } catch (IOException e) { }
            mode = w;
            if (udpRs != null && w.equals("small_rcvbuf") != smallOn) { smallOn = w.equals("small_rcvbuf"); udpRs.setReceiveBufferSize(smallOn ? 4096 : 106496); }
            if (tick % 10 != 0) continue;
            double p99;
            synchronized (lat) { Collections.sort(lat); p99 = lat.isEmpty() ? 0 : lat.get(lat.size() * 99 / 100); lat.clear(); }
            long r = reqs.getAndSet(0), c = calls.getAndSet(0), e = errs.getAndSet(0);
            System.out.printf("stats reqs=%d p99_ms=%.3f errs=%d calls=%d calls_per_req=%.2f accepted=%d open_conns=%d opens=%d file_errs=%d lock_waits=%d udp_lost=%d%n",
                    r, p99, e, c, r + e > 0 ? (double) c / (r + e) : 0.0, accepted.getAndSet(0), openConns.get(),
                    opens.getAndSet(0), ferrs.getAndSet(0), lockWaits.getAndSet(0), udpLost.getAndSet(0));
        }
    }
}
