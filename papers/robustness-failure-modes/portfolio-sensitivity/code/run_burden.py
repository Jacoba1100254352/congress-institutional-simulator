"""Run the secondary diagnostic in an isolated directory. Use no cached adapter classes."""
import os
import subprocess

from prepare import adapt
from run import JAR, PANEL
from verify_replication import ROOT, STUDY, digest, require

BUILD = ROOT / "out/burden"
MAIN = "congresssim.institution.adversary.BurdenStudy"


def run():
    adapt(BUILD)
    original = STUDY / "code/PortfolioStudy.java"
    require(digest(original) == "de523f31c891d0afc6589c08a72e7793750865eae2cf77b581403fa8e2445a75",
            "Review study version before changing diagnostics")
    study = BUILD / original.name
    study.write_text(original.read_text().replace("private static Change change", "static Change change"))
    adapter = BUILD / "PortfolioAdapter.java"
    first = adapter.read_text()
    cue = "PortfolioStudy.observedRisk(latentBill) || billIndex % 2 != 0"
    require(first.count(cue) == 1, "A4 cue must have one use")
    adapter.write_text(first.replace(cue, "PortfolioStudy.observedRisk(latentBill) || "
                                         "(BurdenStudy.parity && billIndex % 2 != 0)"))
    classes = BUILD / "classes"
    classes.mkdir(exist_ok=True)
    subprocess.run(["javac", "--release", "21", "-cp", JAR, "-d", classes, adapter, study,
                    STUDY / "code/BurdenStudy.java"], check=True)
    command = ["java", "-XX:ActiveProcessorCount=2", "-Xmx768m", "-cp",
               os.pathsep.join(map(str, [classes, JAR])), MAIN]
    subprocess.run([*command, BUILD, *map(str, PANEL["A"] + PANEL["B"])], check=True)


if __name__ == "__main__":
    run()
