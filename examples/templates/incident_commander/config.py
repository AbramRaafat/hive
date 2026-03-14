"""Runtime configuration."""

from dataclasses import dataclass
from framework.config import RuntimeConfig

default_config = RuntimeConfig()


@dataclass
class AgentMetadata:
    name: str = "DevOps Incident Commander"
    version: str = "1.0.0"
    description: str = (
        "Automates incident triage by aggregating PagerDuty alerts, searching GitHub "
        "for correlated PRs, creating Jira tracking tickets, and broadcasting to Slack."
    )
    intro_message: str = (
        "Incident Commander online. Please provide the PagerDuty Incident ID "
        "you wish to triage."
    )


metadata = AgentMetadata()
