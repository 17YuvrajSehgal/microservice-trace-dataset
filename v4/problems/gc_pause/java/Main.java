// gc_pause (Java). See ../problem.sh.
import java.nio.file.*;
import java.util.ArrayList;

public class Main {
    static volatile long tickMaxNs = 0;
    static volatile int liveMb = 0;

    public static void main(String[] args) throws Exception {
        String flag = System.getenv().getOrDefault("V4_FLAG", "/dev/shm/v4_fault");
        int target = Integer.parseInt(System.getenv().getOrDefault("LIVE_MB_java", "190"));
        Thread ticker = new Thread(() -> {             // wants to run every 10 ms; measures how late it is
            long next = System.nanoTime();
            for (;;) {
                next += 10_000_000L;
                long d = next - System.nanoTime();
                if (d > 0) try { Thread.sleep(d / 1_000_000, (int) (d % 1_000_000)); } catch (InterruptedException e) { }
                long late = System.nanoTime() - next;
                if (late > tickMaxNs) tickMaxNs = late;
                if (late > 10_000_000L) next = System.nanoTime();
            }
        }, "ticker");
        ticker.setDaemon(true);
        ticker.start();
        ArrayList<byte[]> live = new ArrayList<>();
        Object sink = null;
        java.util.Random rnd = new java.util.Random(1);
        long report = System.nanoTime() + 1_000_000_000L;
        for (int i = 0;; i++) {
            for (int k = 0; k < 16; k++) sink = new byte[4096];        // 64 KB of garbage per ms
            if (i % 100 == 0) {
                boolean fault = Files.exists(Paths.get(flag));
                // 256 KB pieces, 4 per MB: a 1 MB array is a "humongous" object for G1 and takes twice its size
                if (fault && live.size() < target * 4) for (int k = 0; k < 40 && live.size() < target * 4; k++) live.add(new byte[1 << 18]);
                else if (fault) for (int k = 0; k < 40; k++) live.set(rnd.nextInt(live.size()), new byte[1 << 18]);   // the live set keeps changing
                if (!fault && !live.isEmpty()) live.clear();
                liveMb = live.size() / 4;
            }
            if (System.nanoTime() >= report) {
                System.out.printf("stats pause_max_ms=%.3f live_mb=%d%n", tickMaxNs / 1e6, liveMb);
                tickMaxNs = 0;
                report += 1_000_000_000L;
            }
            Thread.sleep(1);
        }
    }
}
