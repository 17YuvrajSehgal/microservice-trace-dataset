// fsync_storm (Java, FileChannel.force(false) = fdatasync). See ../problem.sh.
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.util.Arrays;
import java.util.concurrent.locks.LockSupport;

public class Main {
    public static void main(String[] args) throws Exception {
        String flag = System.getenv().getOrDefault("V4_FLAG", "/dev/shm/v4_fault");
        FileChannel ch = FileChannel.open(Paths.get("/mnt/v4io/java.log"),
                StandardOpenOption.CREATE, StandardOpenOption.WRITE, StandardOpenOption.APPEND);
        byte[] rec = new byte[256];
        Arrays.fill(rec, (byte) 'r');
        rec[255] = '\n';
        double[] lat = new double[2000];
        int n = 0, fsyncs = 0, fault = 0;
        long next = System.nanoTime(), lastSync = next, report = next + 1_000_000_000L;
        for (;;) {
            long t0 = System.nanoTime();
            ch.write(ByteBuffer.wrap(rec));
            if (fault == 1 || t0 - lastSync >= 1_000_000_000L) { ch.force(false); fsyncs++; lastSync = t0; }
            if (n < lat.length) lat[n++] = (System.nanoTime() - t0) / 1e6;
            if (System.nanoTime() >= report) {
                double[] s = Arrays.copyOf(lat, n);
                Arrays.sort(s);
                System.out.printf("stats writes=%d fsyncs=%d write_p99_ms=%.3f fault=%d%n", n, fsyncs, n > 0 ? s[n * 99 / 100] : 0.0, fault);
                n = 0; fsyncs = 0;
                report += 1_000_000_000L;
                if (System.nanoTime() > report) report = System.nanoTime() + 1_000_000_000L;
                fault = Files.exists(Paths.get(flag)) ? 1 : 0;
            }
            next += 2_000_000L;
            long d;
            if (System.nanoTime() > next) next = System.nanoTime();
            while ((d = next - System.nanoTime()) > 0) LockSupport.parkNanos(d);
        }
    }
}
