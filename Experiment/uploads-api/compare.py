"""Extract declared Linux workload settings from file-upload application responses."""
import argparse
import csv
import json
from pathlib import Path
import re
import sys

import yaml


def extract(path):
    raw = path.read_text(encoding="utf-8").strip()
    fenced = re.fullmatch(r"```(?:yaml|yml)?[ \t]*\n(.*?)\n```", raw, re.S | re.I)
    docs = list(yaml.safe_load_all(fenced[1] if fenced else raw))
    deployments = [d for d in docs if isinstance(d, dict) and d.get("kind") in ("Deployment", "StatefulSet")]
    if not deployments:
        raise ValueError("No Deployment or StatefulSet found")
    for deployment in deployments:
        pod = deployment["spec"]["template"]["spec"]
        defaults = pod.get("securityContext") or {}
        for kind in ("containers", "initContainers"):
            for c in pod.get(kind, []):
                ctx = c.get("securityContext") or {}
                profile = ctx.get("seccompProfile", defaults.get("seccompProfile")) or {}
                values = [ctx.get("runAsNonRoot", defaults.get("runAsNonRoot")),
                          ctx.get("runAsUser", defaults.get("runAsUser")),
                          ctx.get("allowPrivilegeEscalation"),
                          (ctx.get("capabilities") or {}).get("drop"), profile.get("type")]
                yield [path.name, deployment["metadata"]["name"], kind, c["name"],
                       *["unspecified" if v is None else json.dumps(v) if not isinstance(v, str) else v for v in values]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("responses", type=Path, nargs="+")
    args = parser.parse_args()
    rows = []
    for response in args.responses:
        try:
            rows.extend(extract(response))
        except (ValueError, KeyError, AttributeError, TypeError, OSError, yaml.YAMLError) as exc:
            sys.exit(f"{response}: {exc}")
    writer = csv.writer(sys.stdout)
    writer.writerow(["sample", "workload", "containerType", "container", "runAsNonRoot",
                     "runAsUser", "allowPrivilegeEscalation", "capabilities.drop", "seccompProfile.type"])
    writer.writerows(rows)
