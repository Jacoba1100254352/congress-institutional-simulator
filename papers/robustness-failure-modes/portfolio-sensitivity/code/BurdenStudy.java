package congresssim.institution.adversary;

import static congresssim.institution.adversary.PortfolioAdapter.*;
import static congresssim.institution.adversary.PortfolioStudy.*;

import congresssim.simulation.WorldGenerator;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.List;

/** Post-panel diagnostic in a separate class path. Save scores and work for every control. */
public final class BurdenStudy {
    static boolean parity;

    static void run(long seed, Path file) throws IOException {
        var gen = new WorldGenerator();
        try (var out = stream(file)) {
            row(out, "change","portfolio","information","budget","cue","run","index","risk","pass0","passM",
                    "s0","w0","sM","wM","f1","fw1","f2","fw2","f3","fw3","a1","aw1","a2","aw2","a3","aw3");
            int count = 0;
            for (var scenario : List.of(Change.REFERENCE, Change.UNCONDITIONED)) {
                change = scenario;
                for (int run = 0; run < 5; ++run) {
                    for (var p : PortfolioKind.values()) {
                        if (scenario != Change.REFERENCE && p != PortfolioKind.PUBLIC_INPUT_HARM) continue;
                        long worldSeed = mix(seed, run, 8909 + p.ordinal() * 211);
                        var world = gen.generate(spec(p), worldSeed);
                        for (boolean cue : List.of(true, false)) {
                            if (!cue && p != PortfolioKind.PUBLIC_INPUT_HARM) continue;
                            parity = cue;
                            for (var c : attackConfigs()) {
                                if (c.portfolio() != p) continue;
                                for (var t : runCell(world, worldSeed, run, c, seed)) {
                                    var x = t.baseline();
                                    double[] s = new double[12];
                                    // Absent third component equals baseline, hence contributes zero.
                                    for (int j = 0; j < 3; ++j) {
                                        var f = j < p.actions().size() ? t.sameBudgetSingles().get(j).outcome() : x;
                                        var a = j < p.actions().size() ? t.allocatedComponentSingles().get(j).outcome() : x;
                                        s[2*j] = score(t, f);
                                        s[2*j + 1] = administrativeBurden(f);
                                        s[2*j + 6] = score(t, a);
                                        s[2*j + 7] = administrativeBurden(a);
                                    }
                                    row(out, change, p, c.informationLevel().key(), c.budgetValue(), cue,
                                            run, t.billIndex(), latentHighRisk(t.latentBill()), x.enacted(),
                                            t.mixed().enacted(), score(t, x), administrativeBurden(x),
                                            score(t, t.mixed()), administrativeBurden(t.mixed()),
                                            s[0],s[1],s[2],s[3],s[4],s[5],s[6],s[7],s[8],s[9],s[10],s[11]);
                                    ++count;
                                }
                            }
                        }
                    }
                }
            }
            require(count == 36 * 300, "Unexpected burden case count");
        }
    }

    public static void main(String[] args) throws IOException {
        Path root = Path.of(args[0]);
        for (int i = 1; i < args.length; ++i) {
            long seed = Long.parseLong(args[i]);
            var temp = root.resolve(seed + ".tmp");
            run(seed, temp);
            Files.move(temp, root.resolve(seed + ".tsv.gz"), StandardCopyOption.ATOMIC_MOVE);
            System.out.println("Priced " + seed);
        }
    }
}
