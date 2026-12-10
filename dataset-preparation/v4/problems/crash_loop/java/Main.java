// crash_loop (Java): supervisor and worker in one program (V4_ROLE=worker). See ../problem.sh.
import java.nio.file.*;

public class Main {
    public static void main(String[] args) throws Exception {
        String flag = System.getenv().getOrDefault("V4_FLAG", "/dev/shm/v4_fault");
        if ("worker".equals(System.getenv("V4_ROLE"))) {
            if (Files.exists(Paths.get(flag))) {
                System.err.println("worker " + ProcessHandle.current().pid() + ": fatal: bad configuration, exiting");
                System.exit(1);
            }
            System.out.println("worker " + ProcessHandle.current().pid() + ": up");
            for (;;) {                       // the worker re-reads its configuration every 100 ms
                Thread.sleep(100);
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
