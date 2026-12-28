# Run the public API pilot

To test the effect of showing relations between identical declaration cards,
use the [separate matched development study](graph-composition-study.md).
The public pilot below measures question-only responses.

The collector uses the reviewed Lean 4.33 registry. Each plan pins the Git
revision of the clean collector checkout separately from the scientific input
revision in the manifest. Reopen that exact checkout for collection, review
and replay. Keep runs in ignored _out storage or outside the checkout.
Suite hashes also bind the recorded runtime qualification.

Use Python 3.11 or later in a clean checkout with full Git history. The pilot
uses the registered public test contracts and runs without a GPU or Lean.
Choose one model and one track per run. Repeat the same task selection for
every model in the comparison.

| Track | Planned tasks | Reported measures |
| --- | ---: | --- |
| nonlean | 8 | Mathematical rubric, review coverage and response outcomes |
| semantic | 4 in 2 complete contrast pairs | Decision accuracy, jointly correct pairs, rubric coverage and response outcomes |

The semantic contrasts are a diagnostic within closed-book mathematical QA.
Every request contains the question, assumptions, conventions and response
instructions. The public source collection includes worked answers, so report
the run as a public-test pilot. Record known access to tasks or solutions with
`--known-exposure known_prior_access`. Use `no_known_prior_access` only
when supported. The default `unknown` is appropriate when pretraining or
post-training exposure cannot be established. These are operator declarations.
The [Lean v7 guide](../tracks/lean/COURSE_V7.md) defines the protocol for
tool-assisted formal completion with an isolated verifier.
The [matched premise-composition study](graph-composition-study.md) specifies
the separate research experiment on Lean Graph and Functor Hypergraph access.
The [pilot evidence page](https://dakebu.github.io/QuantumComputinglib-QuantumComputingBench/quantumcomputingbench/run/evaluation/graph-evidence/)
joins each task to exact frozen declaration anchors and any supplied Lean course
companion. Its downloadable JSON is for review; keep it outside the model input.

## Collect responses

```sh
python -m pip install -r benchmarks/quantumcomputingbench/requirements.txt
python benchmarks/quantumcomputingbench/scripts/api_eval.py list
python benchmarks/quantumcomputingbench/scripts/api_eval.py prepare --run-dir _out/model-a-nl --track nonlean --provider PROVIDER --model EXACT_MODEL_ID
```

Set the endpoint and key in the shell running the collector. In Bash, for
example:

```sh
export QCB_API_BASE_URL=https://api.deepseek.com
read -rsp 'Model API key: ' QCB_API_KEY
export QCB_API_KEY
```

In PowerShell 7, use `$env:QCB_API_KEY = Read-Host -MaskInput 'Model API key'`
and set `$env:QCB_API_BASE_URL` separately. Use your provider's console or
secret manager. Share neither the credential nor a screenshot showing it.

| API contract | Base URL | Prepare options |
| --- | --- | --- |
| Chat Completions | The provider's documented base before `/chat/completions` | Default `--adapter chat`. Supply `--token-field max_completion_tokens` when the endpoint requires it. |
| Native Anthropic Messages | `https://api.anthropic.com/v1` or an explicitly chosen compatible base | `--adapter anthropic --token-field max_tokens` |
| Local Chat Completions | For example `http://127.0.0.1:8000/v1` | `--adapter chat`. An unauthenticated loopback endpoint can leave the key unset. |

Gemini supports a Chat Completions compatibility base. DeepSeek documents a
compatible Chat API. Other providers can use that adapter if the provider
supports the request and response format. Use exact model IDs and disclose
mutable aliases. See the [Gemini compatibility guide](https://ai.google.dev/gemini-api/docs/openai),
[DeepSeek API guide](https://api-docs.deepseek.com/), and
[Anthropic Messages reference](https://platform.claude.com/docs/en/api/messages).

The plan records the model, task hashes, prompt hashes, output cap, requested
reasoning effort, request timeout and prior exposure declaration. The default output cap is 4,096 tokens.
Chat supports `--reasoning-effort` on compatible providers. When it is omitted,
generation uses provider defaults. A requested cap can cover different token
classes on different APIs. Compare matched profiles and disclose provider
differences. Set a provider-side spending limit or agree the expected spend
before collection. The collector caps new calls and requested output tokens.
The provider determines charges. The report exposes available token usage.

```sh
python benchmarks/quantumcomputingbench/scripts/api_eval.py collect --run-dir _out/model-a-nl --limit 1
python benchmarks/quantumcomputingbench/scripts/api_eval.py export --run-dir _out/model-a-nl --submission _out/model-a-smoke.json --responses _out/model-a-smoke.jsonl
```

Check that the first attempt answered the math task, that the reported model
looks right, and that tokens and duration are plausible. Use the same run
directory for the remaining tasks:

```sh
python benchmarks/quantumcomputingbench/scripts/api_eval.py collect --run-dir _out/model-a-nl --limit 8
python benchmarks/quantumcomputingbench/scripts/api_eval.py export --run-dir _out/model-a-nl --submission _out/model-a-nl-submission.json --responses _out/model-a-nl-responses.jsonl
```

The first attempt counts. The journal reserves each task before sending a
request and uses at most one attempt per task. Resume sends only unreserved
tasks. A lost reply after dispatch remains explicitly uncertain. Rejections,
provider failures, refusals, truncated output and invalid response formats
remain visible. Authentication, model/configuration errors and rate limiting
stop that collection invocation. A changed endpoint or profile needs a fresh
run. Use fresh export filenames. For the semantic pilot use a distinct
directory, `--track semantic` and a maximum of four calls.

## Submit and grade

Send the completed submission JSON privately to a maintainer. It contains the
manifest, prompt fingerprints, final answers and bounded usage records.
Alternatively, send a ZIP containing that one JSON file through an approved
private channel. The CLI reads the JSON file. Keep the response files, SQLite
journal, any separate provider diagnostics and review pack in operator storage.

The maintainer checks out the recorded collector commit, verifies the task and
response bindings and prepares the rubric review:

```sh
python benchmarks/quantumcomputingbench/scripts/api_eval.py review-pack --submission _out/model-a-nl-submission.json --output _out/model-a-nl-review
```

Review the actual arguments independently of the tested model. Accept valid
alternative proofs. Copy the template to `reviews.completed.jsonl`, keep the
exact criterion IDs, weights and response hashes, and complete every mark
and reviewer field. Record the reviewer kind and method. Partial review
coverage is visible and the cohort mean is left ungraded until every planned
task has a reviewed response.

After checking the run configuration, consent and review evidence, a maintainer
recomputes the public projection:

```sh
python benchmarks/quantumcomputingbench/scripts/api_eval.py approve --submission _out/model-a-nl-submission.json --reviews _out/model-a-nl-review/reviews.completed.jsonl --steward STEWARD_ID --output _out/RUN_ID.json
```

Use the run ID in the submission manifest. Omit `--reviews` to publish an
otherwise eligible run with ungraded explanations. Approval requires an
accounting record for every planned task and at least one answered task.
Retain the original submission and review hashes for audit. The code
recomputes scores and validates bindings. Endpoint identity and run provenance
remain operator declarations.

Add only the generated `RUN_ID.json` to
`benchmarks/quantumcomputingbench/data/public/api-evaluations/` in a reviewed
pull request. The publishing workflow reads that directory, validates the
projection and builds the [results page](https://dakebu.github.io/QuantumComputinglib-QuantumComputingBench/quantumcomputingbench/run/results/).
The page lists both pilot conditions separately, links outcomes to source cores
and shows denominators and missing telemetry. Verify the page and its public
JSON download after deployment before announcing new results.

## Design references

- Terminal-Bench and Harbor publish model and agent conditions, outcome
  rates and per-trial artifacts. QCB uses fixed tasks, separate scoring and
  per-task outcomes. [Terminal-Bench](https://www.tbench.ai/) ·
  [Harbor job results](https://docs.harborframework.com/results/view-job-results)
- Inspect records sample-level metadata and preserves work across eval runs.
  QCB applies that principle through task-bound collection and explicit
  interrupted or failed attempts. [Inspect eval sets](https://inspect.aisi.org.uk/eval-sets.html) ·
  [Inspect log format](https://inspect.aisi.org.uk/eval-logs.html)
- LiveBench versions question releases and uses objective scoring where the
  answer format permits it. QCB hashes the pilot and grades contrast decisions
  separately from mathematical arguments. [LiveBench paper](https://arxiv.org/abs/2406.19314)
- SWE-Bench Pro V2 uses isolated regrading and network controls. QCB's
  future Agentic Lean comparisons require grader-controlled fixed roots and
  fresh Lean replay under the existing isolated-verifier gate. [SWE-Bench Pro V2](https://arxiv.org/abs/2610.24206)
