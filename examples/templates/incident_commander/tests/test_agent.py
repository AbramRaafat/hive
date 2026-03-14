"""
Automated test suite for the DevOps Incident Commander agent.
Verifies DAG structural integrity and configuration.
"""

import pytest
from ..agent import default_agent
from ..config import metadata

def test_agent_metadata():
    """Verify that agent metadata is correctly populated."""
    assert metadata.name == "DevOps Incident Commander"
    assert "triage" in metadata.description.lower()

def test_graph_validation():
    """Run the framework's internal static compiler validation."""
    validation = default_agent.validate()
    assert validation["valid"] is True, f"Graph validation failed: {validation.get('errors')}"

def test_graph_structure():
    """Verify nodes and entry points match the architectural design."""
    info = default_agent.info()
    expected_nodes = {"intake", "investigate", "tracking", "broadcast"}
    assert set(info["nodes"]) == expected_nodes
    assert info["entry_node"] == "intake"
    assert "broadcast" in info["terminal_nodes"]

def test_edge_count():
    """Verify the number of edges matches the 4-node conditional design."""
    # intake->investigate, investigate->tracking, investigate->broadcast, tracking->broadcast
    assert len(default_agent.edges) == 4

def test_mcp_config_exists():
    """Verify that the tool registry configuration is present."""
    from pathlib import Path
    mcp_path = Path(__file__).parent.parent / "mcp_servers.json"
    assert mcp_path.exists(), "mcp_servers.json is missing from the template directory"