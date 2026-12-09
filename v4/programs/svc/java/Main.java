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
            opens = new AtomicLong(), ferrs = new AtomicLong(), tmpn = new AtomicLong();
    static String host = "127.0.0.1", tmpDir;            // V4_HOST, V4_TMP_DIR (batch 4)
    static final List<String> files = new ArrayList<>(); // file_scan: /usr/share/doc/*/copyright
    static final List<Double> lat = new ArrayList<>();
    static final List<Object> leaked = Collections.synchronizedList(new ArrayList<>());
    static final byte[] big = new byte[1 << 20];
    static RandomAccessFile readFile;
    static long readSize;
    static int port, workUs;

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

    static void client(boolean churn, boolean retry) {
        Socket c = null;
        byte[] buf = new byte[1024];
        long next = System.nanoTime();
        for (;;) {
            next += 10_000_000L;
            long d = next - System.nanoTime();
            if (d > 0) sleepMs(d / 1_000_000); else next = System.nanoTime();
            long t0 = System.nanoTime();
            boolean ok = false;
            // bad_port: a client set to the wrong port drops its connection and dials one where nothing listens
            boolean bad = mode.equals("bad_port");
            if (bad && c != null) { try { c.close(); } catch (IOException x) { } c = null; }
            for (int i = 0; i < (retry ? 4 : 1) && !ok; i++) {
                try {
                    if (c == null) { c = new Socket(); c.connect(new InetSocketAddress(host, bad ? port + 1 : port), 3000); }
                    c.setSoTimeout(retry ? 20 : 3000);
                    c.getOutputStream().write("R 1024\n".getBytes());
                    new DataInputStream(c.getInputStream()).readFully(buf);
                    ok = true;
                } catch (IOException e) {
                    try { if (c != null) c.close(); } catch (IOException x) { }
                    c = null;
                }
            }
            if ((churn || mode.equals("conn_churn")) && c != null) { try { c.close(); } catch (IOException x) { } c = null; }
            if (!ok) { errs.incrementAndGet(); continue; }
            reqs.incrementAndGet();
            synchronized (lat) { lat.add((System.nanoTime() - t0) / 1e6); }
        }
    }

    public static void main(String[] args) throws Exception {
        String flag = System.getenv().getOrDefault("V4_FLAG", "/dev/shm/v4_fault");
        port = env("V4_PORT", 9100);
        workUs = env("V4_WORK_US", 100);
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
        sleepMs(300);
        boolean churn = env("V4_CHURN", 0) == 1, retry = env("V4_RETRY", 0) == 1;
        for (int i = 0; i < 4; i++) { Thread t = new Thread(() -> client(churn, retry), "client"); t.setDaemon(true); t.start(); }
        for (int tick = 1;; tick++) {
            sleepMs(100);
            String w = "";
            try { w = Files.readString(Paths.get(flag)).trim(); } catch (IOException e) { }
            mode = w;
            if (tick % 10 != 0) continue;
            double p99;
            synchronized (lat) { Collections.sort(lat); p99 = lat.isEmpty() ? 0 : lat.get(lat.size() * 99 / 100); lat.clear(); }
            long r = reqs.getAndSet(0), c = calls.getAndSet(0), e = errs.getAndSet(0);
            System.out.printf("stats reqs=%d p99_ms=%.3f errs=%d calls=%d calls_per_req=%.2f accepted=%d open_conns=%d opens=%d file_errs=%d%n",
                    r, p99, e, c, r + e > 0 ? (double) c / (r + e) : 0.0, accepted.getAndSet(0), openConns.get(),
                    opens.getAndSet(0), ferrs.getAndSet(0));
        }
    }
}
