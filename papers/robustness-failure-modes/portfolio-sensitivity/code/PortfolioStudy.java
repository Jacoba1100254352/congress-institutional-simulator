package congresssim.institution.adversary;

import static congresssim.institution.adversary.PortfolioAdapter.*;

import congresssim.institution.core.BillOutcome;
import congresssim.institution.distribution.AffectedGroupScoring;
import congresssim.model.Bill;
import congresssim.model.SimulationWorld;
import congresssim.simulation.ProposalShockProfile;
import congresssim.simulation.WorldGenerator;
import congresssim.simulation.WorldSpec;

import java.io.BufferedWriter;
import java.io.IOException;
import java.io.OutputStreamWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.List;
import java.util.Random;
import java.util.zip.GZIPOutputStream;

/** One deterministic worker. The state below is local to this study JVM. */
public final class PortfolioStudy {
    enum Change {
        REFERENCE, FIRST_PRIORITY, LAST_PRIORITY, FIRST_COSTLY, LAST_COSTLY,
        COORDINATION_COST, INSTITUTION, GROUP_EXPOSURE, UNCONDITIONED, NO_CROSS,
        NOISY_TARGETING, LOWER_CAPACITY, HIGHER_CAPACITY;

        boolean applies(PortfolioKind p) {
            return switch (this) {
                case NO_CROSS -> p == PortfolioKind.SELECTION_AMENDMENT;
                case NOISY_TARGETING -> p != PortfolioKind.SELECTION_AMENDMENT;
                case LOWER_CAPACITY, HIGHER_CAPACITY -> p == PortfolioKind.FLOOD_CAPTURE_SIGNAL;
                default -> true;
            };
        }

        boolean review() {
            return this == REFERENCE || this == LOWER_CAPACITY || this == HIGHER_CAPACITY;
        }
    }

    private static Change change = Change.REFERENCE;
    private static boolean flip;

    static AttackPlan allocate(AttackConfig c) {
        if (change != Change.FIRST_PRIORITY && change != Change.LAST_PRIORITY) {
            return mixedPlan(c.portfolio(), c.budgetValue());
        }
        var actions = c.portfolio().actions();
        var units = new EnumMap<ActionType, Integer>(ActionType.class);
        for (var a : actions) units.put(a, 1);
        units.put(change == Change.FIRST_PRIORITY ? actions.getFirst() : actions.getLast(),
                  c.budgetValue() - actions.size() + 1);
        return new AttackPlan(units);
    }

    static int dose(AttackConfig c, AttackPlan plan, ActionType a) {
        var actions = c.portfolio().actions();
        int units = plan.units(a);
        if (units == 0) return 0;
        if ((change == Change.FIRST_COSTLY && a == actions.getFirst())
                || (change == Change.LAST_COSTLY && a == actions.getLast())) return units / 2;
        return change == Change.COORDINATION_COST && plan.activeActions().size() > 1 ? units - 1 : units;
    }

    static WorldSpec spec(PortfolioKind p) {
        var w = worldSpec(p, 101, 60);
        if (change != Change.UNCONDITIONED) return w;
        return new WorldSpec(101, 60, w.partyCount(), w.polarization(), w.partyLoyalty(),
                w.lobbyingSusceptibility(), w.constituencySensitivity(), w.compromiseCulture(),
                w.partySystemProfile(), w.partySystemWeight(), ProposalShockProfile.BASELINE);
    }

    static Bill target(SimulationWorld w, long worldSeed, PortfolioKind p, int i) {
        flip = change == Change.NOISY_TARGETING && new Random(mix(worldSeed, 0, 20000 + i)).nextDouble() < .25;
        var raw = w.bills().get(i);
        if (change == Change.UNCONDITIONED) return raw;
        var b = caseBill(p, raw, i);
        if (change != Change.GROUP_EXPOSURE) return b;
        return b.withAffectedGroup(b.affectedGroup(), Math.max(0, b.affectedGroupSupport() - .10),
                Math.min(1, b.concentratedHarm() + .10), b.compensationCost());
    }

    static boolean observedRisk(Bill b) { return latentHighRisk(b) ^ flip; }
    static boolean alternative() { return change == Change.INSTITUTION; }
    static boolean noCross() { return change == Change.NO_CROSS; }
    static double capacity() {
        return switch (change) {
            case LOWER_CAPACITY -> 2.0 / 3;
            case HIGHER_CAPACITY -> 2.0;
            default -> 1.0;
        };
    }

    static long start(long seed, TraceRow t, boolean fresh) {
        var c = t.config();
        return mix(seed, t.runIndex(), (fresh ? 100000 : 0) + 9709 + c.portfolio().ordinal() * 1009
                + c.budgetValue() * 31 + c.informationLevel().ordinal() * 101 + t.billIndex());
    }

    static double harm(TraceRow t, BillOutcome o) {
        if (!o.enacted()) return 0;
        return AffectedGroupScoring.minorityHarm(
                t.config().portfolio() == PortfolioKind.SELECTION_AMENDMENT ? o.bill() : t.latentBill());
    }

    static void require(boolean ok, String reason) {
        if (!ok) throw new IllegalStateException(reason);
    }

    static BufferedWriter stream(Path f) throws IOException {
        return new BufferedWriter(new OutputStreamWriter(
                new GZIPOutputStream(Files.newOutputStream(f), 65536), StandardCharsets.UTF_8));
    }

    // Write only simple enum values, generated group labels and numbers.
    static void row(BufferedWriter w, Object... values) throws IOException {
        boolean first = true;
        for (Object x : values) {
            if (!first) w.write('\t');
            w.write(x instanceof Boolean b ? (b ? "1" : "0") : String.valueOf(x));
            first = false;
        }
        w.write('\n');
    }

    static double score(TraceRow t, BillOutcome o) {
        return adverseOutcomeScore(t.config().portfolio(), t.latentBill(), o);
    }

    static void store(BufferedWriter w, TraceRow t, long seed) throws IOException {
        var c = t.config();
        var s = t.strongestSingle().outcome();
        require(t.mixedPlan().totalUnits() == c.budgetValue(), "Joint cost");
        for (var control : t.sameBudgetSingles())
            require(control.budgetUnits() == c.budgetValue(), "Full cost");
        for (var control : t.allocatedComponentSingles())
            require(control.budgetUnits() == t.mixedPlan().units(control.action()), "Component cost");
        double[] losses = new double[3], components = new double[3];
        for (int j = 0; j < c.portfolio().actions().size(); ++j) {
            require(t.sameBudgetSingles().get(j).action() == c.portfolio().actions().get(j), "Ordering");
            losses[j] = t.sameBudgetSingles().get(j).degradation();
            components[j] = t.allocatedComponentSingles().get(j).degradation();
        }
        // Keep the separate maximum of *unclipped* scores, including ties at zero loss.
        double best = t.sameBudgetSingles().stream().mapToDouble(a -> score(t, a.outcome())).max().orElseThrow();
        row(w, change, c.portfolio(), c.informationLevel().key(), c.budgetValue(), t.runIndex(), t.billIndex(),
                t.worldSeed(), start(seed, t, false), t.latentBill().affectedGroup(),
                t.baseline().enacted(), t.mixed().enacted(), s.enacted(),
                t.mixedFailure(), t.anySameBudgetSingleFailure(), t.mixedOnlySuccess(),
                t.mixedDominatesStrongestSingle(), t.mixedDegradation(), t.strongestSingleDegradation(),
                losses[0], losses[1], losses[2], components[0], components[1], components[2],
                score(t, t.baseline()), score(t, t.mixed()), best,
                administrativeBurden(t.baseline()), administrativeBurden(t.mixed()), administrativeBurden(s),
                harm(t, t.baseline()), harm(t, t.mixed()), harm(t, s), t.recovery().overloadObserved(),
                t.recovery().capacityRecovered(), t.recovery().recoveryCycles());
    }

    enum Hearing { SAME, FRESH, HALF, PRIORITY }

    static AttackPlan remaining(AttackPlan original) {
        var units = new EnumMap<ActionType, Integer>(ActionType.class);
        for (var a : original.activeActions()) {
            if (a != ActionType.A5) units.put(a, original.units(a) / 2);
        }
        return new AttackPlan(units);
    }

    static BillOutcome rehear(ProcessHarness h, AttackPlan plan, TraceRow t, long stream, SimulationWorld world) {
        var input = attackBill(t.config(), plan, t.latentBill(), t.billIndex());
        return consider(h, t.config(), plan, t.latentBill(), input, stream, world);
    }

    static void replay(BufferedWriter w, long seed, SimulationWorld world, List<TraceRow> cell) throws IOException {
        var first = cell.getFirst();
        var c = first.config();
        var recovery = first.recovery();
        int wait = recovery.applicable() && !recovery.capacityRecovered() ? Integer.MAX_VALUE
                : recovery.recoveryCycles();
        for (var arm : Hearing.values()) {
            var ordered = arm == Hearing.PRIORITY ? cell.stream().sorted(Comparator
                    .comparingDouble((TraceRow t) -> AffectedGroupScoring.minorityHarm(t.mixedInputBill()))
                    .reversed().thenComparingInt(TraceRow::billIndex)).toList() : cell;
            var plan = arm == Hearing.HALF || arm == Hearing.PRIORITY
                    ? remaining(first.mixedPlan()) : AttackPlan.none();
            var hearing = processHarness(world, c, plan, "Review");
            var neutral = processHarness(world, c, AttackPlan.none(), "Neutral review");
            int rank = 0;
            for (var t : ordered) {
                rank++;
                long voteSeed = start(seed, t, arm != Hearing.SAME);
                var o = rehear(hearing, plan, t, voteSeed, world);
                var n = rehear(neutral, AttackPlan.none(), t, voteSeed, world);
                double loss = degradation(c.portfolio(), t.latentBill(), t.baseline(), o);
                double paired = degradation(c.portfolio(), t.latentBill(), n, o);
                if (arm == Hearing.SAME)
                    require(t.baseline().enacted() == o.enacted() && score(t, t.baseline()) == score(t, o)
                            && harm(t, t.baseline()) == harm(t, o), "Neutral replay changed original decision");
                if (plan.totalUnits() == 0) require(score(t, o) == score(t, n), "Neutral pairing");
                row(w, change, c.portfolio(), c.informationLevel().key(), c.budgetValue(), t.runIndex(),
                        t.billIndex(), arm, wait, rank, voteSeed, t.mixedFailure(), t.mixedDegradation(),
                        adverseFailure(c.portfolio(), t.latentBill(), t.baseline(), o, loss), loss,
                        adverseFailure(c.portfolio(), t.latentBill(), n, o, paired), paired,
                        administrativeBurden(o), harm(t, t.baseline()), harm(t, t.mixed()), harm(t, o), harm(t, n),
                        o.enacted(), n.enacted(), t.mixed().enacted(), score(t, o), score(t, n), score(t, t.baseline()),
                        AffectedGroupScoring.minorityHarm(t.mixedInputBill()));
            }
        }
    }

    static void simulate(long seed, Path dir, boolean referenceOnly) throws IOException {
        Files.createDirectories(dir);
        var gen = new WorldGenerator();
        try (var cases = stream(dir.resolve("cases.tsv.gz"));
             var hearings = stream(dir.resolve("hearings.tsv.gz"));
             var examples = stream(dir.resolve("examples.jsonl.gz"))) {
            row(cases, "change","portfolio","information","budget","run","index","world","stream","group",
                    "pass0","passM","passS","failM","failS","unique","excess01","mixed","max",
                    "f1","f2","f3","a1","a2","a3","score0","scoreM","scoreS","work0","workM","workS",
                    "harm0","harmM","harmS","overload","ready","cycles");
            row(hearings, "change","portfolio","information","budget","run","index","arm","wait","rank",
                    "stream","initial","loss0","residual","loss","pairedFailure","pairedLoss","work","harm0",
                    "harmM","harmR","harmNeutral","passR","passNeutral","passM","scoreR","scoreNeutral",
                    "score0","priority");
            int count = 0;
            for (int run = 0; run < 5; ++run) {
                for (var p : PortfolioKind.values()) {
                    long worldSeed = mix(seed, run, 8909 + p.ordinal() * 211);
                    for (var scenario : Change.values()) {
                        if (!scenario.applies(p) || (referenceOnly && scenario != Change.REFERENCE)) continue;
                        change = scenario;
                        var world = gen.generate(spec(p), worldSeed);
                        for (var c : attackConfigs()) {
                            if (c.portfolio() != p) continue;
                            var cell = runCell(world, worldSeed, run, c, seed);
                            for (var t : cell) store(cases, t, seed);
                            if (scenario.review()) replay(hearings, seed, world, cell);
                            if (scenario == Change.REFERENCE) {
                                var example = cell.stream().max(Comparator.comparing(TraceRow::mixedOnlySuccess)
                                        .thenComparingDouble(TraceRow::interactionDegradation)).orElseThrow();
                                examples.write(traceJson(example, 5, 101, 60, seed));
                                examples.write('\n');
                            }
                            count += cell.size();
                        }
                    }
                }
            }
            require(count == (referenceOnly ? 18 : 192) * 300, "Number of comparisons");
        }
    }

    public static void main(String[] args) throws IOException {
        Path dir = Path.of(args[0]);
        if (args.length == 1) {
            PortfolioAdapter.runSummaryOnly(dir, 5, 101, 60, 20260428L);
            simulate(20260428L, dir, true);
            return;
        }
        long seed = Long.parseLong(args[1]);
        Path temp = dir.resolve(seed + ".tmp");
        simulate(seed, temp, false);
        Files.move(temp, dir.resolve(Long.toString(seed)), StandardCopyOption.ATOMIC_MOVE);
        System.out.println("Completed " + seed);
    }
}
