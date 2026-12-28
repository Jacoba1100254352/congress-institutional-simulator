"""Build the offline framework comparison without the general validation corpus."""
import argparse
from pathlib import Path
import re

from pack import HERE, ROOT, build_rule, collect, emit_archive

ARTICLE = "paper/acm-ci-framework/acm-ci-framework"
APPENDIX = "paper/technical-appendix/odd-d-appendix"
INPUTS = (
    "src/main/java/*.java", "src/test/java/*.java", "data/calibration/empirical-benchmarks.csv",
    "paper/references.bib", "paper/pdf-manifest.json",
    "paper/scripts/FrameworkProbe.java", "paper/scripts/framework_contrast.py",
    "paper/scripts/generate_figures.py", "paper/scripts/reading_copy.py",
    "paper/scripts/odd_reading.py", "paper/scripts/check_word_count.py",
    "paper/scripts/write_pdf_manifest.py",
    "paper/evidence/framework-*.csv", "paper/evidence/framework.html",
    "paper/evidence/odd-d-appendix.html", "paper/evidence/contrast-design.md",
    "paper/evidence/claims.md", "paper/evidence/literature-and-sources.md",
    "scripts/reporting/run_seed_robustness.py",
    "reports/simulation-campaign-v21-paper.csv", "reports/seed-robustness-summary.csv",
    "reports/chamber-family-champions.md", "reports/all-scenarios-baseline.csv",
    "reports/house-agenda-control-calibration-metrics.csv",
    "reports/house-agenda-control-calibration-monte-carlo.csv",
    "reports/house-agenda-control-source-audit-sensitivity.csv",
    "data/validation/raw/house_agenda_control.csv",
    "data/validation/raw/house_agenda_control.metadata.md",
    "reports/legislative-executive-action-diagnostic.csv",
    "reports/presidential-choice-study-metrics.csv",
    "reports/presidential-choice-study-predictions.csv",
)


def package(out):
    inputs = list(INPUTS)
    for doc in (ARTICLE, APPENDIX):
        inputs.extend((doc+".tex", doc+".pdf"))
        tex = (ROOT/(doc+".tex")).read_text()
        inputs.extend("paper/"+name+".tex" for name in re.findall(r"\\input\{(figures/[\w_]+)\}", tex))
    local = {"Makefile": "framework.mk", "README.md": "framework-review.md.in",
             "check_framework.py": "check_framework.py"}
    files = collect(inputs + [str(HERE.relative_to(ROOT)/f) for f in local.values()])
    for name, source in local.items():
        files[name] = files.pop(str(HERE.relative_to(ROOT)/source))
    files["Makefile"] = (build_rule()+"\n").encode() + files["Makefile"]
    emit_archive("framework-core.zip", files, out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT/"dist"/"studies")
    package(parser.parse_args().out)
