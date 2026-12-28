import congresssim.experiment.CampaignRunner;
import java.nio.file.Path;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/** Replay the public campaign in its original order, retaining unrounded focal cells. */
public final class FrameworkProbe {
    private static final Set<String> KEYS = Set.of(
            "simple-majority", "simple-majority-alternatives-pairwise",
            "simple-majority-no-support-revision",
            "simple-majority-alternatives-pairwise-no-support-revision");

    public static void main(String[] args) throws Exception {
        Locale.setDefault(Locale.ROOT);
        System.out.println("runs,seed,caseKey,scenarioKey,totalBills,enactedBills,productivity,"
                + "compromise,amendmentMovement,weakPublicMandatePassage,minorityHarm,"
                + "administrativeCost,welfarePerSubmittedBill,welfare");
        for (int runs : List.of(120, 24)) {
            for (int seed : List.of(20260428, 20260429, 20260430, 20260501, 20260502)) {
                if (runs == 120 && seed != 20260428) continue;
                var dir = Path.of(args[0], runs + "-" + seed);
                var campaign = CampaignRunner.runV21Paper(dir, runs, 101, 60, seed);
                if (campaign.rows().size() != 46 * 37)
                    throw new IllegalStateException("Unexpected scenario or case count");
                for (var row : campaign.rows()) {
                    if (!KEYS.contains(row.scenarioKey())) continue;
                    var r = row.report();
                    System.out.printf("%d,%d,%s,%s,%d,%d,%s,%s,%s,%s,%s,%s,%s,%s%n",
                            runs, seed, row.caseKey(), row.scenarioKey(),
                            r.totalBills(), r.enactedBills(), r.productivity(), r.compromiseScore(),
                            r.averageAmendmentMovement(), r.weakPublicMandatePassageRate(),
                            r.minorityHarmIndex(), r.administrativeCostIndex(),
                            r.welfarePerSubmittedBill(), r.averagePublicBenefit());
                }
                System.err.printf("Verified shape and retained focal cells for %d worlds, seed %d%n", runs, seed);
            }
        }
    }
}
