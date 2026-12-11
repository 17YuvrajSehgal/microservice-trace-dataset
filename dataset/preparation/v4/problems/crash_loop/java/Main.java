// crash_loop (Java): supervisor and worker in one program (V4_ROLE=worker). See ../problem.sh.
import java.nio.file.*;

public class Main {
    static boolean abort(String flag) { try { return Files.readString(Paths.get(flag)).trim().equals("abort"); } catch (Exception e) { return false; } }

    // crash_signal: a write to address 0 kills the JVM itself with SIGSEGV (no Java exception can do that)
    static void crash() throws Exception {
        Class<?> u = Class.forName("sun.misc.Unsafe");
        java.lang.reflect.Field f = u.getDeclaredField("theUnsafe");
        f.setAccessible(true);
        u.getMethod("putAddress", long.class, long.class).invoke(f.get(null), 0L, 0L);
    }

    public static void main(String[] args) throws Exception {
        String flag = System.getenv().getOrDefault("V4_FLAG", "/dev/shm/v4_fault");
        if ("worker".equals(System.getenv("V4_ROLE"))) {
            long start = System.nanoTime();
            if (Files.exists(Paths.get(flag)) && !abort(flag)) {
                System.err.println("worker " + ProcessHandle.current().pid() + ": fatal: bad configuration, exiting");
                System.exit(1);
            }
            System.out.println("worker " + ProcessHandle.current().pid() + ": up");
            for (;;) {                       // the worker re-reads its configuration every 100 ms
                Thread.sleep(100);
                if (abort(flag)) { if (System.nanoTime() - start >= 2_000_000_000L) crash(); continue; }   // word abort: 2 s of normal work, then a fault signal
                if (Files.exists(Paths.get(flag))) { System.err.println("worker " + ProcessHandle.current().pid() + ": fatal: bad configuration after reload, exiting"); System.exit(1); }
            }
        }
        String cmd = System.getenv().getOrDefault("V4_CMD", "java -cp . Main");
        long restarts = 0, report = System.nanoTime() + 1_000_000_000L, restartAt = 0;
        Process child = null;
        for (;;) {
            long now = System.nanoTime();
            if (child == null && now >= restartAt) {
                ProcessBuilder pb = new ProcessBuilder("/bin/sh", "-c", "exec " + cmd).inheritIO();
                pb.environment().put("V4_ROLE", "worker");
                child = pb.start();
            }
            if (child != null && !child.isAlive()) { child = null; restarts++; restartAt = now + 100_000_000L; }
            if (now >= report) {
                System.out.println("stats restarts=" + restarts + " worker_up=" + (child != null ? 1 : 0));
                restarts = 0;
                report += 1_000_000_000L;
            }
            Thread.sleep(10);
        }
    }
}
