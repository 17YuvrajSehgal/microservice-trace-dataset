// io_stall (Java): append 4 KB and force (fsync) every 5 ms, reporting how long each took.
// See ../problem.sh.
// V4_BUFFERED=1 (batch 4, writeback_throttle): 1 MB per write, no fsync, every 1 ms (up to ~1 GB/s of dirty pages),
// at positions cycling over 256 MB so the file stays that size. Unset: the io_stall/fsync behaviour above, unchanged.
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.util.concurrent.locks.LockSupport;

public class Main {
    public static void main(String[] args) throws Exception {
        boolean buffered = "1".equals(System.getenv("V4_BUFFERED"));
        FileChannel ch = buffered
                ? FileChannel.open(Paths.get("/mnt/v4io/java.dat"), StandardOpenOption.CREATE, StandardOpenOption.WRITE)
                : FileChannel.open(Paths.get("/mnt/v4io/java.dat"), StandardOpenOption.CREATE, StandardOpenOption.WRITE, StandardOpenOption.APPEND);
        byte[] b = new byte[buffered ? 1 << 20 : 4096];
        long pos = 0, step = buffered ? 1_000_000L : 5_000_000L;
        java.util.Arrays.fill(b, (byte) 'x');
        long ops = 0, sum = 0, mx = 0, next = System.nanoTime(), report = next + 1_000_000_000L;
        for (;;) {
            long t0 = System.nanoTime();
            if (buffered) { ch.write(ByteBuffer.wrap(b), pos); pos = (pos + b.length) % (256L << 20); }
            else { ch.write(ByteBuffer.wrap(b)); ch.force(true); }
            long d = System.nanoTime() - t0;
            ops++; sum += d; mx = Math.max(mx, d);
            if (System.nanoTime() >= report) {
                System.out.printf("stats ops=%d op_avg_ms=%.3f op_max_ms=%.3f%n", ops, ops > 0 ? sum / 1e6 / ops : 0.0, mx / 1e6);
                ops = sum = mx = 0;
                report += 1_000_000_000L;
                if (System.nanoTime() > report) report = System.nanoTime() + 1_000_000_000L;
            }
            next += step;
            if (System.nanoTime() > next) next = System.nanoTime();
            long w;
            while ((w = next - System.nanoTime()) > 0) LockSupport.parkNanos(w);
        }
    }
}
