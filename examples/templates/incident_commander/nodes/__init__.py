"""Node definitions for DevOps Incident Commander."""

from framework.graph import NodeSpec


intake_node = NodeSpec(
    id="intake",
    name="Incident Intake",
    description="Fetches PagerDuty incident metadata based on the provided incident ID",
    node_type="event_loop",
    client_facing=True,
    max_node_visits=0,
    input_keys=[],
    output_keys=["incident_context"],
    system_prompt="""\
You are the intake specialist for the DevOps Incident Commander.

**STEP 1 — Greet and collect Incident Details:**
Ask the user for two things:
1. The PagerDuty Incident ID that triggered the alarm.
2. The target GitHub repository associated with the impacted service (e.g., 'owner/repo').

After your message, call ask_user() to wait for the user's response.

**STEP 2 — Fetch Incident Context:**
Once provided, use the `pagerduty_get_incident` tool to fetch the incident details using the ID.
Extract the timestamp of the incident and the name of the impacted service.

**STEP 3 — Store the context:**
Combine the findings and the target repository into a JSON object and store it:
set_output("incident_context", '{"incident_id": "...", "timestamp": "...", "service_name": "...", "target_repo": "..."}')
""",
    tools=["pagerduty_get_incident"],
)


investigate_node = NodeSpec(
    id="investigate",
    name="GitHub Investigation",
    description="Queries GitHub for merged PRs related to the service within a 2-hour window",
    node_type="event_loop",
    max_node_visits=0,
    input_keys=["incident_context"],
    output_keys=["github_findings", "commits_found"],
    system_prompt="""\
You are the investigation node. 

**STEP 1 — Analyze the window:**
Parse the timestamp from the `incident_context`. Calculate a 2-hour time window prior to this timestamp.

**STEP 2 — Query GitHub:**
Use the `github_list_pull_requests` tool. 
- Extract the owner and repository name from the `target_repo` field in `incident_context`.
- Filter or search for PRs merged within your calculated 2-hour window that might mention the `service_name`.
*(If the tool returns an error such as 301, 403, or 404, gracefully handle it by assuming no commits were found. Set `commits_found` to "false" and proceed without escalating).*

**STEP 3 — Store findings:**
Evaluate if relevant commits were found.
- set_output("commits_found", "true" if relevant PRs exist else "false")
- set_output("github_findings", "<JSON string containing list of PR titles, links, and authors. If none, output an empty array>")
""",
    tools=["github_list_pull_requests", "github_search_code"],
)

tracking_node = NodeSpec(
    id="tracking",
    name="Jira Tracking",
    description="Creates a high-severity Jira ticket with the incident and GitHub context",
    node_type="event_loop",
    max_node_visits=0,
    input_keys=["incident_context", "github_findings"],
    output_keys=["jira_ticket"],
    system_prompt="""\
You are the issue tracking node.

**STEP 1 — Create Jira Ticket:**
Using `incident_context` and `github_findings`, format a high-severity incident description. 
Execute the Jira tool to create the issue in the target project.

**STEP 2 — Store the ticket URL:**
set_output("jira_ticket", "<JSON string containing the created Jira ticket URL and ID>")
""",
    tools=["jira_create_issue"],
)

broadcast_node = NodeSpec(
    id="broadcast",
    name="Slack Broadcast",
    description="Compiles a final triage summary and broadcasts it to the incident response channel",
    node_type="event_loop",
    client_facing=True,
    max_node_visits=0,
    input_keys=["incident_context", "github_findings", "jira_ticket"],
    output_keys=["broadcast_status"],
    system_prompt="""\
You are the incident broadcast node.

**STEP 1 — Format Summary:**
Compile a Markdown summary containing:
1. PagerDuty Incident link and service name.
2. Suspect GitHub PRs (if any).
3. Jira Tracking ticket URL (if generated, otherwise state "No suspected commits found, Jira creation bypassed").

**STEP 2 — Broadcast:**
Use the Slack tool to post this summary to the designated incident channel (e.g., #incident-response).

**STEP 3 — Present to user (text only):**
Notify the user that the triage summary has been broadcast successfully, and display the summary you posted.
Call ask_user() to see if they need any further queries run.

**STEP 4 — Conclude:**
When the user is satisfied: set_output("broadcast_status", "completed")
""",
    tools=[],
)

__all__ = [
    "intake_node",
    "investigate_node",
    "tracking_node",
    "broadcast_node",
]
