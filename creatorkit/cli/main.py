"""Main CLI entry point"""

import click
import json
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown
from datetime import datetime

from ..config import get_settings
from ..core import MemoryManager
from ..observability import setup_logging, get_logger, MetricsCollector, Evaluator
from ..protocols import AgentRegistry, Coordinator
from ..agents import (
    ContentIdeaAgent,
    ReelScriptAgent,
    CaptionAgent,
    CarouselAgent,
    ThumbnailAgent,
    SchedulerAgent,
    AssetChecklistAgent
)

console = Console()


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """CreatorKit CLI - Multi-Agent Content Generator & Planner"""
    setup_logging()


@cli.command()
@click.option("--topic", "-t", required=True, help="Content topic")
@click.option("--platform", "-p", default="instagram", help="Target platform")
@click.option("--count", "-c", default=3, help="Number of content ideas")
@click.option("--format", "-f", type=click.Choice(["json", "text"]), default="text", help="Output format")
def generate(topic, platform, count, format):
    """Generate complete content package"""
    
    logger = get_logger("cli")
    logger.info(f"Starting content generation for topic: {topic}")
    
    # Initialize memory
    memory = MemoryManager()
    
    # Initialize agents
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Initializing agents...", total=None)
        
        content_idea_agent = ContentIdeaAgent()
        reel_script_agent = ReelScriptAgent()
        caption_agent = CaptionAgent()
        carousel_agent = CarouselAgent()
        thumbnail_agent = ThumbnailAgent()
        scheduler_agent = SchedulerAgent()
        asset_checklist_agent = AssetChecklistAgent()
        
        # Register agents
        AgentRegistry.register(content_idea_agent)
        AgentRegistry.register(reel_script_agent)
        AgentRegistry.register(caption_agent)
        AgentRegistry.register(carousel_agent)
        AgentRegistry.register(thumbnail_agent)
        AgentRegistry.register(scheduler_agent)
        AgentRegistry.register(asset_checklist_agent)
        
        progress.update(task, description="✓ Agents initialized")
    
    console.print(Panel.fit(
        f"[bold cyan]CreatorKit Content Generator[/bold cyan]\n"
        f"Topic: [yellow]{topic}[/yellow]\n"
        f"Platform: [yellow]{platform}[/yellow]\n"
        f"Ideas: [yellow]{count}[/yellow]",
        border_style="cyan"
    ))
    
    # Initialize coordinator
    coordinator = Coordinator()
    metrics = MetricsCollector()
    evaluator = Evaluator()
    
    all_results = {}
    
    # Step 1: Generate content ideas
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Generating content ideas...", total=None)
        
        result = content_idea_agent.execute({
            "topic": topic,
            "platform": platform,
            "count": count
        })
        
        if result.success:
            all_results["ideas"] = result.output
            memory.store("content_ideas", result.output)
            progress.update(task, description=f"✓ Generated {len(result.output['ideas'])} content ideas")
        else:
            console.print(f"[red]✗ Failed to generate ideas: {result.error}[/red]")
            return
    
    # Display ideas
    if format == "text":
        _display_ideas(result.output["ideas"])
    
    # Step 2: Process each idea (parallel where possible)
    ideas = result.output["ideas"]
    
    for idx, idea in enumerate(ideas[:count], 1):
        console.print(f"\n[bold cyan]Processing Idea {idx}/{count}: {idea['title']}[/bold cyan]")
        
        idea_results = {}
        
        # Sequential: Generate script/carousel based on format
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            
            if idea["format"] == "reel":
                task = progress.add_task("Writing reel script...", total=None)
                result = reel_script_agent.execute({"idea": idea})
                if result.success:
                    idea_results["script"] = result.output
                    progress.update(task, description="✓ Reel script complete")
                    
                    if format == "text":
                        _display_script(result.output)
            
            elif idea["format"] == "carousel":
                task = progress.add_task("Designing carousel slides...", total=None)
                result = carousel_agent.execute({"idea": idea})
                if result.success:
                    idea_results["carousel"] = result.output
                    progress.update(task, description="✓ Carousel slides complete")
                    
                    if format == "text":
                        _display_carousel(result.output)
        
        # Parallel: Generate caption, thumbnail, checklist
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Generating supporting content...", total=None)
            
            parallel_results = coordinator.execute_parallel(
                ["caption_agent", "thumbnail_agent", "asset_checklist_agent"],
                {"idea": idea, "platform": platform}
            )
            
            for result in parallel_results:
                if result.success:
                    if result.agent_name == "caption_agent":
                        idea_results["caption"] = result.output
                    elif result.agent_name == "thumbnail_agent":
                        idea_results["thumbnail"] = result.output
                    elif result.agent_name == "asset_checklist_agent":
                        idea_results["checklist"] = result.output
            
            progress.update(task, description="✓ Supporting content complete")
        
        if format == "text":
            _display_caption(idea_results.get("caption", {}))
            _display_thumbnail(idea_results.get("thumbnail", {}))
        
        all_results[f"idea_{idx}"] = idea_results
    
    # Step 3: Generate posting schedule
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Creating posting schedule...", total=None)
        
        result = scheduler_agent.execute({
            "content_count": count,
            "platform": platform
        })
        
        if result.success:
            all_results["schedule"] = result.output
            memory.store("posting_schedule", result.output)
            progress.update(task, description="✓ Schedule created")
            
            if format == "text":
                _display_schedule(result.output)
    
    # Step 4: Evaluate content
    console.print("\n[bold cyan]Evaluating Content Quality[/bold cyan]")
    
    evaluations = []
    for idx, idea in enumerate(ideas[:count], 1):
        idea_result = all_results.get(f"idea_{idx}", {})
        
        if "script" in idea_result:
            eval_result = evaluator.evaluate(
                idea_result["script"]["script"],
                "reel_script"
            )
            evaluations.append(eval_result)
        
        if "caption" in idea_result:
            eval_result = evaluator.evaluate(
                idea_result["caption"]["caption"],
                "caption"
            )
            evaluations.append(eval_result)
    
    if format == "text" and evaluations:
        _display_evaluations(evaluations)
    
    # Save results
    memory.store("generation_results", all_results)
    memory.save_session()
    
    # Save metrics
    metrics_summary = metrics.get_summary()
    metrics_file = metrics.save()
    
    # Output results
    if format == "json":
        output = {
            "topic": topic,
            "platform": platform,
            "timestamp": datetime.now().isoformat(),
            "results": all_results,
            "metrics": metrics_summary,
            "evaluations": [e.model_dump() for e in evaluations]
        }
        console.print_json(data=output)
    else:
        console.print(f"\n[bold green]✓ Content generation complete![/bold green]")
        console.print(f"Session saved: {memory.session_id}")
        console.print(f"Metrics saved: {metrics_file}")
    
    logger.info("Content generation complete")


@cli.command()
@click.option("--topic", "-t", required=True, help="Content topic")
@click.option("--platform", "-p", default="instagram", help="Target platform")
@click.option("--count", "-c", default=5, help="Number of ideas")
def plan(topic, platform, count):
    """Generate content ideas and schedule only"""
    
    console.print(Panel.fit(
        f"[bold cyan]Content Planning Mode[/bold cyan]\n"
        f"Topic: [yellow]{topic}[/yellow]\n"
        f"Platform: [yellow]{platform}[/yellow]",
        border_style="cyan"
    ))
    
    # Initialize agents
    content_idea_agent = ContentIdeaAgent()
    scheduler_agent = SchedulerAgent()
    
    AgentRegistry.register(content_idea_agent)
    AgentRegistry.register(scheduler_agent)
    
    # Generate ideas
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Generating content ideas...", total=None)
        
        result = content_idea_agent.execute({
            "topic": topic,
            "platform": platform,
            "count": count
        })
        
        if result.success:
            progress.update(task, description=f"✓ Generated {len(result.output['ideas'])} ideas")
            _display_ideas(result.output["ideas"])
        else:
            console.print(f"[red]✗ Failed: {result.error}[/red]")
            return
    
    # Generate schedule
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Creating schedule...", total=None)
        
        result = scheduler_agent.execute({
            "content_count": count,
            "platform": platform
        })
        
        if result.success:
            progress.update(task, description="✓ Schedule created")
            _display_schedule(result.output)
        else:
            console.print(f"[red]✗ Failed: {result.error}[/red]")


@cli.command()
@click.argument("content", type=str)
@click.option("--type", "-t", default="general", help="Content type")
def evaluate(content, type):
    """Evaluate content quality"""
    
    evaluator = Evaluator()
    result = evaluator.evaluate(content, type)
    
    _display_evaluations([result])


@cli.command()
def agents():
    """List all available agents"""
    
    agents_info = [
        ("content_idea_agent", "Generates creative content ideas"),
        ("reel_script_agent", "Creates video scripts for reels"),
        ("caption_agent", "Writes captions and hashtags"),
        ("carousel_agent", "Designs carousel slide content"),
        ("thumbnail_agent", "Generates thumbnail concepts"),
        ("scheduler_agent", "Creates posting schedules"),
        ("asset_checklist_agent", "Generates asset checklists")
    ]
    
    table = Table(title="Available Agents", show_header=True, header_style="bold cyan")
    table.add_column("Agent Name", style="yellow")
    table.add_column("Description")
    
    for name, desc in agents_info:
        table.add_row(name, desc)
    
    console.print(table)


# Display helper functions

def _display_ideas(ideas):
    """Display content ideas"""
    table = Table(title="Content Ideas", show_header=True, header_style="bold cyan")
    table.add_column("#", style="cyan", width=3)
    table.add_column("Title", style="yellow")
    table.add_column("Type", style="green")
    table.add_column("Format", style="magenta")
    
    for idea in ideas:
        table.add_row(
            str(idea["id"]),
            idea["title"],
            idea["type"],
            idea["format"]
        )
    
    console.print(table)


def _display_script(script_data):
    """Display reel script"""
    console.print(Panel(
        script_data["script"],
        title=f"[bold]Reel Script: {script_data['title']}[/bold]",
        border_style="green"
    ))


def _display_carousel(carousel_data):
    """Display carousel slides"""
    console.print(f"\n[bold cyan]Carousel: {carousel_data['title']}[/bold cyan]")
    
    for slide in carousel_data["slides"]:
        console.print(f"\n[yellow]Slide {slide['slide_number']} ({slide['type']})[/yellow]")
        console.print(f"Title: {slide['title']}")
        if "content" in slide:
            console.print(f"Content: {slide['content'][:100]}...")


def _display_caption(caption_data):
    """Display caption"""
    if not caption_data:
        return
    
    console.print(Panel(
        f"{caption_data['caption']}\n\n[dim]Hashtags:[/dim]\n{' '.join(caption_data['hashtags'][:10])}",
        title="[bold]Caption & Hashtags[/bold]",
        border_style="blue"
    ))


def _display_thumbnail(thumbnail_data):
    """Display thumbnail concept"""
    if not thumbnail_data:
        return
    
    console.print(f"\n[bold cyan]Thumbnail Concept[/bold cyan]")
    console.print(f"Dimensions: {thumbnail_data['dimensions']['width']}x{thumbnail_data['dimensions']['height']}")
    console.print(f"Primary Color: {thumbnail_data['color_scheme']['primary']}")


def _display_schedule(schedule_data):
    """Display posting schedule"""
    table = Table(title="Posting Schedule", show_header=True, header_style="bold cyan")
    table.add_column("#", style="cyan", width=3)
    table.add_column("Date", style="yellow")
    table.add_column("Day", style="green")
    table.add_column("Time", style="magenta")
    table.add_column("Score", style="blue")
    
    for item in schedule_data["schedule"]:
        table.add_row(
            str(item["post_number"]),
            item["date"],
            item["day"],
            item["time"],
            str(item["engagement_score"])
        )
    
    console.print(table)


def _display_evaluations(evaluations):
    """Display evaluation results"""
    table = Table(title="Content Evaluation", show_header=True, header_style="bold cyan")
    table.add_column("Type", style="yellow")
    table.add_column("Overall Score", style="green")
    table.add_column("Length", style="blue")
    table.add_column("Engagement", style="magenta")
    table.add_column("Feedback", style="white")
    
    for eval_result in evaluations:
        feedback = eval_result.feedback[0] if eval_result.feedback else "N/A"
        table.add_row(
            eval_result.content_type,
            f"{eval_result.overall_score:.1f}/100",
            f"{eval_result.scores.get('length', 0):.0f}",
            f"{eval_result.scores.get('engagement', 0):.0f}",
            feedback[:50] + "..." if len(feedback) > 50 else feedback
        )
    
    console.print(table)


if __name__ == "__main__":
    cli()
