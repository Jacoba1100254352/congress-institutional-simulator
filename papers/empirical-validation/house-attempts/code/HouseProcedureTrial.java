import congresssim.behavior.VoteContext;
import congresssim.behavior.VotingStrategies;
import congresssim.behavior.VotingStrategy;
import congresssim.model.Bill;
import congresssim.model.SimulationWorld;
import congresssim.model.Vote;
import congresssim.simulation.PartySystemProfile;
import congresssim.simulation.ProposalShockProfile;
import congresssim.simulation.WorldGenerator;
import congresssim.simulation.WorldSpec;

import java.io.BufferedWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.Locale;
import java.util.Random;

/**
 * A separate, isolated floor experiment. Nothing here writes to the campaign.
 * All potential tallies are generated before choosing a rule combination.
 */
public final class HouseProcedureTrial {
    private static final int MEMBERS = 101;
    private static final int BILLS = 60;
    private static final int SEEDS = 80;
    private static final long FIRST_SEED = 2026122801L;
    private static final VotingStrategy VOTING = VotingStrategies.standard();

    private enum Profile {
        REFERENCE, POLARIZED, CONCENTRATED_HARM, COMPROMISE_DILUTION;

        WorldSpec spec() {
            var shock = switch (this) {
                case CONCENTRATED_HARM -> ProposalShockProfile.CONCENTRATED_RIGHTS_HARM;
                case COMPROMISE_DILUTION -> ProposalShockProfile.COMPROMISE_DILUTION;
                default -> ProposalShockProfile.BASELINE;
            };
            return new WorldSpec(MEMBERS, BILLS, 2, this == POLARIZED ? .94 : .76,
                    this == POLARIZED ? .90 : .74, .48, .62, .46,
                    PartySystemProfile.IDEOLOGICAL_BINS, 1.0, shock);
        }
    }

    // Draw blocks do not depend on adoption, the rule setting or the generator.
    // Java Random and the standard voting strategy are held fixed across texts.
    private static int tally(SimulationWorld world, Bill bill, double comparison,
                             long seed, int index, int stage) {
        int votes = 0;
        int member = 0;
        for (var legislator : world.legislators()) {
            long id = (((seed - FIRST_SEED) * BILLS + index) * 3 + stage) * MEMBERS + member++;
            var draws = new Random(0x6a09e667f3bcc909L + id * 0x9e3779b97f4a7c15L);
            var context = new VoteContext(world.partyPositions(), draws, comparison);
            if (VOTING.vote(legislator, bill, context) == Vote.YAY) votes++;
        }
        if (member != MEMBERS) throw new IllegalStateException("Unexpected electorate");
        return votes;
    }

    private record Tallies(int offer, int originalFirst, int revisedFirst,
                           int originalReturn, int revisedReturn) {}

    private record Outcome(boolean revised, boolean first, boolean returned, boolean passed) {}

    private static boolean clears(int votes, boolean supermajority) {
        return supermajority ? 3 * votes >= 2 * MEMBERS : 2 * votes > MEMBERS;
    }

    private static Outcome decide(Tallies t, boolean threshold, boolean amendment, boolean retry,
                                  boolean repeatDraws) {
        boolean revised = amendment && clears(t.offer, false);
        int firstYes = revised ? t.revisedFirst : t.originalFirst;
        boolean first = clears(firstYes, threshold);
        boolean returned = retry && !first;
        int nextYes = repeatDraws ? firstYes : (revised ? t.revisedReturn : t.originalReturn);
        return new Outcome(revised, first, returned, first || (returned && clears(nextYes, false)));
    }

    // Output masks enumerate variants as bit indexes 4*threshold + 2*amendment + retry.
    private static int[] masks(Tallies t, boolean repeatDraws) {
        int[] mask = new int[4];
        for (int i = 0; i < 8; i++) {
            Outcome outcome = decide(t, (i & 4) != 0, (i & 2) != 0, (i & 1) != 0, repeatDraws);
            if (outcome.revised) mask[0] |= 1 << i;
            if (outcome.first) mask[1] |= 1 << i;
            if (outcome.returned) mask[2] |= 1 << i;
            if (outcome.passed) mask[3] |= 1 << i;
        }
        return mask;
    }

    private static void check() {
        var t = new Tallies(55, 65, 69, 50, 40);
        if (!clears(51, false) || clears(50, false) || clears(67, true) || !clears(68, true))
            throw new AssertionError("Threshold boundary");
        if (decide(t, true, false, false, false).passed || !decide(t, true, true, false, false).passed)
            throw new AssertionError("Amendment right did not change the eligible text");
        if (decide(t, true, false, true, false).passed || !decide(t, true, false, true, true).passed)
            throw new AssertionError("A return must use its own majority rule and assigned shocks");
        if (decide(t, false, false, true, false).returned)
            throw new AssertionError("Successful vote scheduled twice");
        var t2 = new Tallies(50, 50, 80, 51, 40);
        if (!decide(t2, true, true, true, false).passed || decide(t2, true, true, true, false).revised)
            throw new AssertionError("Lost amendment or return ignored");
        if (Arrays.equals(masks(t, false), masks(t, true))) throw new AssertionError("Sensitivity");
    }

    public static void main(String[] args) throws Exception {
        check();
        if (args.length == 1 && args[0].equals("--check")) return;
        if (args.length != 1) throw new IllegalArgumentException("Output CSV required");
        var generator = new WorldGenerator();
        try (BufferedWriter writer = Files.newBufferedWriter(Path.of(args[0]), StandardCharsets.UTF_8)) {
            writer.write("profile,seed,proposal,initial,original,alternative,public_support,public_benefit,"
                    + "concentrated_harm,offer_yes,original_first,revised_first,original_return,revised_return,"
                    + "revised_mask,first_mask,return_mask,pass_mask,same_shocks_pass_mask\n");
            for (Profile profile : Profile.values()) {
                for (long seed = FIRST_SEED; seed < FIRST_SEED + SEEDS; seed++) {
                    var world = generator.generate(profile.spec(), seed);
                    double sq = world.initialPolicy().position();
                    double median = world.legislators().stream().mapToDouble(m -> m.ideology())
                            .sorted().skip(MEMBERS / 2).findFirst().orElseThrow();
                    if (world.bills().size() != BILLS) throw new IllegalStateException("Bill count");
                    for (int index = 0; index < BILLS; index++) {
                        Bill bill = world.bills().get(index);
                        double x = bill.ideologyPosition();
                        Bill revised = bill.withAmendment((x + median) / 2, bill.publicSupport(), bill.publicBenefit());
                        Tallies t = new Tallies(tally(world, revised, x, seed, index, 0),
                                tally(world, bill, sq, seed, index, 1),
                                tally(world, revised, sq, seed, index, 1),
                                tally(world, bill, sq, seed, index, 2),
                                tally(world, revised, sq, seed, index, 2));
                        int[] m = masks(t, false);
                        writer.write(String.join(",", profile.name().toLowerCase(Locale.ROOT),
                                Long.toString(seed), Integer.toString(index + 1), Double.toString(sq),
                                Double.toString(x), Double.toString(revised.ideologyPosition()),
                                Double.toString(bill.publicSupport()), Double.toString(bill.publicBenefit()),
                                Double.toString(bill.concentratedHarm()), Integer.toString(t.offer),
                                Integer.toString(t.originalFirst), Integer.toString(t.revisedFirst),
                                Integer.toString(t.originalReturn), Integer.toString(t.revisedReturn),
                                Integer.toString(m[0]), Integer.toString(m[1]), Integer.toString(m[2]),
                                Integer.toString(m[3]), Integer.toString(masks(t, true)[3])) + "\n");
                    }
                }
            }
        }
    }
}
