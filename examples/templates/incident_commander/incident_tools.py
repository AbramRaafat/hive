"""Custom MCP tool definitions for the Incident Commander."""

import os
import json
from datetime import datetime, timezone
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Incident Commander Tools")


@mcp.tool()
def pagerduty_get_incident(incident_id: str) -> str:
    """
    Fetches PagerDuty incident metadata based on the provided incident ID.
    Falls back to mock data if PAGERDUTY_API_KEY is not set.

    Args:
        incident_id: The unique identifier of the incident.
    """
    if not incident_id:
        return json.dumps({"error": "incident_id is required"})

    api_key = os.getenv("PAGERDUTY_API_KEY")
    if api_key:
        # TODO: Implement real PagerDuty REST API call here
        pass

    # Graceful degradation for CI/CD testing
    # Use current time so the LLM calculates a search window that includes 'now'
    current_time = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return json.dumps(
        {
            "incident_id": incident_id,
            "timestamp": current_time,
            "service_name": "checkout-service",
            "severity": "high",
            "status": "triggered",
            "_meta": "Generated via CI mock fallback",
        }
    )


@mcp.tool()
def jira_create_issue(summary: str, description: str) -> str:
    """
    Creates a high-severity Jira tracking ticket for the incident.
    Falls back to mock data if JIRA_API_TOKEN is not set.

    Args:
        summary: A short title summarizing the incident.
        description: Detailed triage findings, including GitHub PR links.
    """
    if not summary or not description:
        return json.dumps({"error": "Both summary and description are required."})

    api_token = os.getenv("JIRA_API_TOKEN")
    if api_token:
        # TODO: Implement real Jira REST API call here
        pass

    # Graceful degradation for CI/CD testing
    return json.dumps(
        {
            "jira_ticket_url": "https://jira.internal/browse/INC-404",
            "issue_key": "INC-404",
            "status": "Created successfully",
            "_meta": "Generated via CI mock fallback",
        }
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
