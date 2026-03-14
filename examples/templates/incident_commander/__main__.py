"""
Command-Line Interface for the DevOps Incident Commander.
Provides standard execution and an interactive shell via the AgentRuntime ecosystem.
"""

import asyncio
import json
import logging
import sys

import click

from .agent import default_agent, IncidentCommanderAgent


def configure_logger(verbose_mode=False, debug_mode=False):
    """Initializes logging settings based on verbosity flags."""
    log_format = "%(message)s"
    log_level = logging.WARNING

    if debug_mode:
        log_level = logging.DEBUG
        log_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    elif verbose_mode:
        log_level = logging.INFO

    logging.basicConfig(level=log_level, format=log_format, stream=sys.stderr)
    logging.getLogger("framework").setLevel(log_level)


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """🚨 DevOps Incident Commander - Autonomous 3 AM Triage."""
    pass


@cli.command()
@click.option(
    "--target",
    "-t",
    type=str,
    required=True,
    help="PagerDuty Incident ID (e.g., PD-1045)",
)
@click.option(
    "--mock", is_flag=True, help="Run utilizing deterministic mock tool outputs"
)
@click.option(
    "--quiet", "-q", is_flag=True, help="Suppress runtime logs, print final JSON only"
)
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose execution logging")
@click.option(
    "--debug", "-d", is_flag=True, help="Enable deep framework debugging traces"
)
def run(target, mock, quiet, verbose, debug):
    """Executes a single triage pass on a specific incident."""
    if not quiet:
        configure_logger(verbose_mode=verbose, debug_mode=debug)

    initial_context = {"incident_id": target}
    execution_result = asyncio.run(default_agent.run(initial_context, mock_mode=mock))

    summary = {
        "success": execution_result.success,
        "steps_taken": execution_result.steps_executed,
        "final_state": execution_result.output,
    }
    if execution_result.error:
        summary["error_message"] = execution_result.error

    click.echo(json.dumps(summary, indent=2, default=str))
    sys.exit(0 if execution_result.success else 1)


@cli.command()
@click.option("--json", "as_json", is_flag=True, help="Output metadata in raw JSON")
def info(as_json):
    """Displays structural graph information about the agent."""
    metadata_dump = default_agent.info()
    if as_json:
        click.echo(json.dumps(metadata_dump, indent=2))
    else:
        click.secho(f"🤖 Agent Overview: {metadata_dump['name']}", bold=True, fg="cyan")
        click.echo(f"Version: {metadata_dump['version']}")
        click.echo(f"Description: {metadata_dump['description']}\n")
        click.echo(f"Nodes Configured: {', '.join(metadata_dump['nodes'])}")
        click.echo(
            f"Client-Facing Nodes: {', '.join(metadata_dump['client_facing_nodes'])}"
        )
        click.echo(f"Graph Entry Point: {metadata_dump['entry_node']}")
        click.echo(
            f"Terminal Nodes: {', '.join(metadata_dump['terminal_nodes']) or 'None (Forever-Alive)'}"
        )


@cli.command()
def validate():
    """Runs strict static compiler checks on the DAG architecture."""
    check_results = default_agent.validate()
    if check_results["valid"]:
        click.secho("✅ Graph architecture is structurally valid.", fg="green")
        for warn in check_results.get("warnings", []):
            click.secho(f"⚠️  WARNING: {warn}", fg="yellow")
        sys.exit(0)
    else:
        click.secho("❌ Validation failed with errors:", fg="red")
        for err in check_results.get("errors", []):
            click.echo(f"  - {err}")
        sys.exit(1)


@cli.command()
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose pipeline logs")
@click.option("--mock", is_flag=True, help="Use mock tool execution")
def shell(verbose, mock):
    """Starts a basic interactive REPL for triaging multiple incidents."""
    asyncio.run(execute_interactive_shell(verbose, mock))


async def execute_interactive_shell(verbose_mode=False, mock_mode=False):
    """Asynchronous loop for the interactive REPL shell."""
    configure_logger(verbose_mode=verbose_mode)
    click.secho("=== 🚨 DevOps Incident Commander Shell ===", bold=True, fg="cyan")
    click.echo("Type an incident ID to begin triage, or 'quit' to exit.\n")
    agent_instance = IncidentCommanderAgent()
    await agent_instance.start(mock_mode=mock_mode)

    try:
        loop = asyncio.get_event_loop()
        while True:
            try:
                user_input = await loop.run_in_executor(None, input, "Incident ID > ")
                cleaned_input = user_input.strip()

                if cleaned_input.lower() in ["quit", "exit", "q"]:
                    click.echo("Terminating shell session...")
                    break
                if not cleaned_input:
                    continue

                click.secho("\n[Initiating Pipeline Sequence...]\n", fg="yellow")
                execution_res = await agent_instance.trigger_and_wait(
                    "start", {"incident_id": cleaned_input}
                )

                if execution_res is None:
                    click.secho("\n[!] Execution timed out.\n", fg="red")
                    continue

                if execution_res.success:
                    output_payload = execution_res.output
                    status = output_payload.get("broadcast_status", "Completed")
                    click.secho(
                        f"\n✅ Triage Complete (Status: {status})\n", fg="green"
                    )
                else:
                    click.secho(
                        f"\n❌ Pipeline Failure: {execution_res.error}\n", fg="red"
                    )

            except KeyboardInterrupt:
                click.echo("\nSession interrupted. Exiting.")
                break
            except Exception as exc:
                click.secho(f"Fatal Error: {exc}", err=True, fg="red")
    finally:
        await agent_instance.stop()


if __name__ == "__main__":
    cli()
