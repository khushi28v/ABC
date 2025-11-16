## CreatorKit CLI Architecture

### Overview
CreatorKit CLI is a Python-based, headless, multi-agent content generation system designed for social media creators. The application exposes a command-line interface that orchestrates a collection of domain-specific agents to ideate, plan, and package content deliverables such as reels, captions, carousel slides, thumbnails, posting schedules, and asset checklists.

### Core Concepts
- **Agents**: Each agent extends a common `Agent` base class that provides shared dependencies (logger, metrics, memory, and tool access). Agents operate on an `AgentContext` object and produce structured `AgentOutput` payloads.
- **Tools**: Lightweight utilities (e.g., audience persona retrieval, trend analysis, scheduling heuristics) that agents can compose to enrich their outputs.
- **Session Memory**: A pluggable memory layer (`SessionMemory`) that retains conversation history, generated artifacts, and evaluation results across agent runs within a session.
- **A2A Protocol**: Agents can request hand-offs or data from their peers through an Agent-to-Agent (A2A) protocol mediated by the orchestrator.
- **Observability**: `AgentLogger` captures chronological logs, and `MetricsTracker` records execution metrics (counts, durations, evaluation scores) for downstream inspection.
- **Evaluation Pipeline**: The `EvaluationPipeline` evaluates agent outputs (e.g., coherence, on-brand voice, actionability) and feeds results back into memory and metrics.

### Execution Flow
1. **CLI Entrypoint** (`cli.py`): Parses user input (topic, audience, tone, platform, etc.), initializes dependencies, and kicks off the workflow.
2. **Workflow Coordination** (`workflow.py`): Runs a sequenced + parallel plan:
   - `StrategyAgent` ideates overarching themes and hooks.
   - Parallel agents (`ReelAgent`, `CaptionAgent`, `CarouselAgent`, `ThumbnailAgent`) craft deliverables based on strategy outputs.
   - `ScheduleAgent` creates a publishing cadence.
   - `ChecklistAgent` enumerates required assets and next steps.
3. After each agent run, the evaluation pipeline scores outputs and metrics/logs are updated.
4. Aggregated results are rendered in a consolidated CLI report (optionally in JSON via `--format json`).

### Concurrency Model
Parallel stages use `concurrent.futures.ThreadPoolExecutor` to execute independent agents simultaneously. The orchestrator collects outputs, merges evaluation results, and shares necessary context via session memory.

### Extensibility
- New agents can be added by subclassing `Agent` and registering them with the workflow.
- Tools are plain callables adhering to the `Tool` interface.
- Memory providers can be swapped by implementing the `BaseMemory` protocol.
- Metrics emission can be extended (e.g., integrate Prometheus) by replacing the `MetricsTracker` implementation.

### Folder Structure
```
creatorkit_cli/
  __init__.py
  cli.py
  workflow.py
  agent_context.py
  agents/
    __init__.py
    base.py
    strategy.py
    reel.py
    caption.py
    carousel.py
    thumbnail.py
    schedule.py
    checklist.py
  tools/
    __init__.py
    persona.py
    trend.py
    calendar.py
  memory/
    __init__.py
    session.py
  evaluation/
    __init__.py
    pipeline.py
  observability/
    __init__.py
    logger.py
    metrics.py
  protocols/
    __init__.py
    a2a.py
```

