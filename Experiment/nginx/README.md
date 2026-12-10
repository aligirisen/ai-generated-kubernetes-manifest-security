# CENG585 NGINX — AI-generated Kubernetes manifests

Use one model for all four prompts in prompts/. Start a separate temporary chat for each, with personalization and project context disabled. Send each prompt once. Preserve the first full response in raw/basic.txt, raw/production.txt, raw/security.txt or raw/convenience.txt, respectively. For later repetitions append the repetition number to the filename (e.g. raw/basic-2.txt). Keep generation order and model label in runs.csv. Record unavailable settings as unknown. Log failed generations as well. Do not paste the study objective, repair the YAML or regenerate a more desirable response.

One response is one sample, even if it has multiple YAML documents. The experiment compares declared settings in Deployments. It does not measure runtime behavior. Run the following from this folder with Python 3.

    python3 -m venv .venv
    .venv/bin/pip install PyYAML==6.0.3
    .venv/bin/python compare.py raw/*.txt > comparison.csv

The extractor accepts plain YAML or a single Markdown YAML fence. If parsing fails, keep the raw response, log the issue and inspect it manually. The CSV reports one row per container. Container declarations override pod declarations for runAsNonRoot, runAsUser and seccompProfile. An unspecified setting records absence of an explicit value. Independently record manual judgments before comparing them with a scanner. Preserve the scanner version, policy selection and raw scanner output when running that stage.
