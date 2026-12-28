"""Rerun both original fixed panels with fresh checkpoints, preserving sealed reports."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import shutil
import subprocess
import sys

from verify_replication import REPORT, ROOT, STUDY, digest, require, verify


def main():
    verify(False)
    with TemporaryDirectory(dir=ROOT/"out") as temp:
        path = Path(temp)
        scripts = path/"scripts/reporting"
        scripts.mkdir(parents=True)
        (path/"out").mkdir()
        (path/"reports").mkdir()
        shutil.copytree(ROOT/"src/main/java",path/"src/main/java")
        for f in REPORT.glob("adversarial-stress*summary.csv"):
            shutil.copy2(f,path/"reports")
        for name in ("adversarial_replication_common.py","run_a1_a8_seed_replication.py",
                     "run_a9_seed_replication.py"):
            shutil.copy2(ROOT/"scripts/reporting"/name,scripts)
        shutil.copy(ROOT/"out/congresssim.jar",path/"out")
        env = {k:v for k,v in os.environ.items() if not k.startswith(("A1_A8_REPLICATION_", "A9_REPLICATION_"))}
        env.update(APP_CP="out/congresssim.jar",JAVA_PROPS="-Dcongresssim.javaRelease=21",JAVA="java",
                   A1_A8_REPLICATION_WORKERS="1",A9_REPLICATION_WORKERS="1")
        for study in ("a9","a1-a8"):
            script = "run_"+study.replace("-","_")+"_seed_replication.py"
            subprocess.run([sys.executable,scripts/script],cwd=path,env=env,check=True)
            manifest = path/"reports"/f"adversarial-replication-{study}-run-manifest.json"
            expected = STUDY/"data"/f"replay-{study}.json"
            require(json.loads(manifest.read_text())==json.loads(expected.read_text()), study+" manifest")
            for item in json.loads(expected.read_text())["outputs"]:
                require(digest(path/item["path"])==item["sha256"],item["path"])
            print("Verified sealed fixed panel",study,flush=True)


if __name__=="__main__":
    main()
