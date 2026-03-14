# DevOps Incident Commander

An autonomous triage agent that gathers context across the technology stack deterministically during production incidents. This agent automates the initial investigation phase correlating alerts with code changes—before an on-call engineer even opens their laptop.

## Architecture

The agent executes a 4-node `event_loop` Directed Acyclic Graph (DAG) featuring conditional routing and Human-in-the-Loop (HITL) capability.

```text
intake (client_facing) -> investigate -> (Conditional Fork)
                                             |-> tracking (if code changes found) -> broadcast (client_facing)
                                             |-> broadcast (if no code changes found)

```

### Nodes

1. **intake (client_facing):** Orchestrates the collection of the PagerDuty Incident ID and the target GitHub repository. It retrieves incident metadata and calculates the temporal investigation window.
2. **investigate:** Performs automated queries against GitHub to identify Pull Requests merged within a strict 2-hour window prior to the incident timestamp.
3. **tracking:** Synthesizes investigation findings into a technical summary and instantiates a high-severity Jira issue for auditability.
4. **broadcast (client_facing):** Generates a Markdown-formatted triage report, prompts the operator for a target Slack channel, and executes the broadcast.

## Design Decisions

* **Dynamic Repository Scoping:** To ensure portability, the agent dynamically accepts the target repository at runtime. This allows it to be tested against sandboxed environments without hardcoded constraints.
* **Graceful Degradation:** The logic is designed to "fail open." If external tools (Slack/GitHub) encounter credential errors or API shifts, the agent persists by outputting findings to the local UI rather than terminating.
* **Deterministic Mock Tooling:** To ensure this template is runnable out-of-the-box for reviewers, the PagerDuty and Jira integrations are provided via a **local mock MCP server**. This removes the need for external account setup while proving the orchestration logic.

## Tool Registry

* **Global Server (hive-tools):** Uses standard `github_list_pull_requests`, `github_search_code`, and `slack_send_message`.
* **Local Mock Server (incident-tools):** Implements `pagerduty_get_incident` and `jira_create_issue` locally via FastMCP for zero-config E2E testing.

## Usage and Testing

### 1. Web UI (Interactive End-to-End Test)

```powershell
.\hive.ps1 open

```

Provide Incident ID `PD-1045` and your sandbox repo. Use dummy strings for any requested cloud credentials to trigger the graceful degradation summary.

### 2. Automated Test Suite

```powershell
uv run pytest examples/templates/incident_commander/

```

### 3. Static Validation

```powershell
uv run python -m examples.templates.incident_commander validate

```

### 4. Local Interactive Shell

```powershell
uv run python -m examples.templates.incident_commander shell --verbose

```




### Verification Checklist
(You can paste this directly into the "Verification" or "Testing" section of your GitHub Pull Request description)

**Verification**
* ✅ **Ruff Linting** — Passed with zero errors or unused imports.
* ✅ **Ruff Formatting** — Applied consistent project styling across all module files.
* ✅ **Static Validation** — `validate()` returned `Valid: True` with 0 errors and 0 warnings.
* ✅ **Graph Integrity** — Confirmed 4-node, 4-edge structure with `intake` entry and `broadcast` terminal nodes.
* ✅ **Template Unit Tests** — 5 isolated tests passed (verifying metadata, edges, and tool configurations).
* ✅ **Manual E2E Test** — Verified via Web UI; successfully navigated conditional fork and dynamic HITL prompts.

