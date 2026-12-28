"""Create the separate Java study adapter in a build directory. Never modify the simulator sources."""
from pathlib import Path
import argparse
import re

from verify_replication import ROOT, digest, require

SOURCE = ROOT / "src/main/java/congresssim/institution/adversary/A9MixedAdversaryPortfolioStressRunner.java"
PIN = "bd9bdd9260b30d1c86ae35a02a5135424cf8a8c9f1e795967014c8b6f15364ec"


def adapt(output):
    require(digest(SOURCE) == PIN, "The study targets a specific A9 implementation")
    text = SOURCE.read_text().replace(SOURCE.stem, "PortfolioAdapter")
    text = re.sub(r"(?m)^\tprivate ", "\t", text)  # expose only to the same study package
    def edit(old, new, count=1):
        nonlocal text
        require(text.count(old) == count, ("Review adapter site", old, text.count(old)))
        text = text.replace(old, new)

    edit("AttackPlan mixedPlan = mixedPlan(config.portfolio(), config.budgetValue());",
         "AttackPlan mixedPlan = PortfolioStudy.allocate(config);")
    edit("Bill latentBill = caseBill(config.portfolio(), world.bills().get(billIndex), billIndex);",
         "Bill latentBill = PortfolioStudy.target(world, worldSeed, config.portfolio(), billIndex);")
    # Only processing intensities change. Control billing, budget validation
    # and allocations in the reported plans retain the actual raw budget.
    text, n = re.subn(r"plan\.units\((ActionType\.A[1-8])\)", r"PortfolioStudy.dose(config, plan, \1)", text)
    require(n == 13, ("Changed dose sites", n))
    edit("int interactionUnits = Math.min(cloneDecoyUnits, poisonUnits);",
         "int interactionUnits = PortfolioStudy.noCross() ? 0 : Math.min(cloneDecoyUnits, poisonUnits);")
    edit("AlternativeSelectionRule.PAIRWISE_MAJORITY,",
         "PortfolioStudy.alternative() ? AlternativeSelectionRule.CLOSEST_TO_CHAMBER_MEDIAN : "
         "AlternativeSelectionRule.PAIRWISE_MAJORITY,")
    edit("AffirmativeThresholdRule.supermajority(0.64)",
         "PortfolioStudy.alternative() ? AffirmativeThresholdRule.simpleMajority() : "
         "AffirmativeThresholdRule.supermajority(0.64)")
    edit("VotingStrategies.antiCapture(),",
         "PortfolioStudy.alternative() ? VotingStrategies.standard() : VotingStrategies.antiCapture(),")
    edit("CAPACITY_UNITS,\n\t\t\t\tRECOVERY_UNITS_PER_CYCLE,",
         "CAPACITY_UNITS * PortfolioStudy.capacity(),\n\t\t\t\tRECOVERY_UNITS_PER_CYCLE * PortfolioStudy.capacity(),")
    # Corruption affects the actor, never the adverse outcome or the above/below risk classification for scoring.
    boundary = text.index("static ControlResult controlResult(")
    prefix = text[:boundary]
    require(prefix.count("latentHighRisk(latentBill)") == 4, "Check targeting sites")
    text = prefix.replace("latentHighRisk(latentBill)", "PortfolioStudy.observedRisk(latentBill)") + text[boundary:]
    output.mkdir(parents=True, exist_ok=True)
    (output / "PortfolioAdapter.java").write_text(text)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    adapt(p.parse_args().out)
