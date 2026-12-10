# Security Analysis of AI-Generated Kubernetes Deployment Manifests

Ali Rıza Girişen · CENG 585 Computer Systems Security · December 2026

**[Read the article (PDF)](CENG585_Security_Analysis_K8s_Manifests.pdf)** · [Browse the 60 samples (CSV)](Experiment/experiment-index.csv)

Does asking an AI assistant for a production-ready or secure deployment change what it generates? This project compares four prompt strategies across five Kubernetes workloads, with three responses per combination. The results and the original test records can be reviewed directly on GitHub.

## Results at a glance

Production and Security prompts produced fewer failed Kubescape checks on average than Basic and Convenience prompts. Each group contains 15 responses. A failed check counts once per response, even when several resources in that response fail the same check.

| Prompt strategy | Total failed checks | Mean per response | Responses meeting all five custom checks |
| --- | ---: | ---: | ---: |
| Basic | 333 | 22.20 | 1 of 15 |
| Production | 133 | 8.87 | 11 of 15 |
| Security | 130 | 8.67 | 13 of 15 |
| Convenience | 315 | 21.00 | 2 of 15 |

The last column counts responses that explicitly declared all five settings in Table 2 of the article. The [sample index](Experiment/experiment-index.csv) records each response’s score in the column `explicit_controls_out_of_5`.

## What happened when NGINX started?

The first Basic and Security samples used the same NGINX image digest. The Security sample failed fewer static checks, yet its startup command tried to edit a configuration file on a read-only filesystem.

| Observation | Basic | Security |
| --- | --- | --- |
| Failed Kubescape checks | [23 checks](Experiment/scans/nginx/basic.json) | [7 checks](Experiment/scans/nginx/security.json) |
| Pods ready | 3 of 3 | 0 of 3 within 120 seconds |
| Request to the Service | [HTTP 200](Experiment/runtime/nginx/basic.txt) | [Connection failed](Experiment/runtime/nginx/security.txt) |

To follow the failure, open the [Security manifest](Experiment/scans/nginx/security.yaml) and find `sed -i` and `readOnlyRootFilesystem`. The command tries to change the listening port to 8080. In the [container output](Experiment/runtime/nginx/security.txt), search for `Read-only file system` to see why the edit failed. In the [pod events](Experiment/runtime/nginx/security-pod-describe.txt), search for `connection refused` to see what happened when the health checks contacted port 8080.

## Follow a sample from prompt to result

1. Open the [NGINX Security prompt](Experiment/nginx/prompts/security.txt) to see the exact instruction sent to the model.
2. Read the [first response](Experiment/nginx/raw/security.txt) and the [YAML submitted to Kubescape](Experiment/scans/nginx/security.yaml).
3. Open the [Kubescape report](Experiment/scans/nginx/security.json) for individual control decisions or the [NGINX comparison table](Experiment/nginx/comparison.csv) for the extracted security settings.

The other workloads follow the same layout: [whoami API](Experiment/backend-api), [PostgreSQL](Experiment/postgres), [Redis](Experiment/redis) and [file-upload API](Experiment/uploads-api). A filename with no numeric suffix identifies the first response. The suffixes `-2` and `-3` identify the second and third responses to the same prompt.

## Repeat the NGINX Security scan

Download or clone the repository, then open a terminal in the folder containing this README and `CENG585_Security_Analysis_K8s_Manifests.pdf`. This file scan needs internet access on the first run to fetch the control definitions. It runs locally without Minikube or a Kubernetes cluster.

**1. Install Kubescape and check its version.** On Linux or macOS, the official installer accepts a release tag. The [experiment version record](Experiment/scans/kubescape-version.txt) reports **v4.0.21**. If that version is already installed, skip the first command. Windows users can download the matching binary from the [v4.0.21 release](https://github.com/kubescape/kubescape/releases/tag/v4.0.21). See the [installation guide](https://kubescape.io/docs/install-cli/) for platform-specific instructions.

```sh
curl -fsSL https://raw.githubusercontent.com/kubescape/kubescape/master/install.sh | bash -s -- -v v4.0.21
export PATH="$HOME/.kubescape/bin:$PATH"
kubescape version
```

**2. Scan the first NGINX Security manifest.** This command writes a fresh report named `nginx-security-rerun.json` in the current folder. The archived report stays in the experiment directory.

```sh
kubescape scan Experiment/scans/nginx/security.yaml --format json --format-version v2 --output nginx-security-rerun.json
```

**3. Compare the result.** The [archived report](Experiment/scans/nginx/security.json) contains **7 distinct failed control IDs**: `C-0030`, `C-0061`, `C-0076`, `C-0211`, `C-0236`, `C-0237` and `C-0260`. To check the new report automatically, use the optional command below if `jq` is installed. It lists each failed ID once across all resources. Kubescape's control definitions can change independently of the CLI version, so a later scan may produce a different list.

```sh
jq '[.results[].controls[] | select(.status.status == "failed") | .controlID] | unique | {count: length, ids: .}' nginx-security-rerun.json
```

## Other measurements

- **Custom checks.** Each workload folder contains its prompts, raw responses, generation log (`runs.csv`), extraction script (`compare.py`) and saved results (`comparison.csv`). The [NGINX instructions](Experiment/nginx/README.md) show how to run the extractor.
- **Runtime test.** Section 4.3 of the article describes the two namespaces, 120-second rollout window and HTTP request. The [cluster record](Experiment/runtime/cluster-info.txt) and [NGINX logs](Experiment/runtime/nginx) document the original run.
