# Agent Swarm Orchestrator

Ein leichtgewichtiges Multi-Agent-Framework mit LLM-basierter dynamischer Task-Verteilung und MCP-Tool-Integration.

## Konzept

- **Dynamische Agent-Auswahl**: Ein LLM-Controller entscheidet, welcher Agent als nächstes agiert
- **Reflexions-Schleife**: Agenten reflektieren ihre eigenen Entscheidungen
- **MCP-Integration**: Nahtlose Integration mit dem Model Context Protocol
- **Selbst-Modifikation**: Agenten können ihre eigene Konfiguration anpassen

## Architektur

```
┌─────────────────┐
│   Task Queue    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ LLM Controller  │ ◄── Entscheidet nächste Aktion
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌───────┐ ┌───────┐
│Agent 1│ │Agent 2│
└───┬───┘ └───┬───┘
    │         │
    └────┬────┘
         ▼
┌─────────────────┐
│  Reflection     │ ◄── Evaluiert Ergebnisse
└─────────────────┘
```

## Installation

```bash
pip install -e .
```

## Usage

```python
from swarm import AgentSwarm

swarm = AgentSwarm(
    agents=[...],
    controller_llm=llm
)

result = await swarm.run("Erledige Aufgabe X")
```

## Status

Experimentell - Alpha

## Inspiration

- aiwaves-cn/agents (LLM-Controller)
- Microsoft/AutoGen (Multi-agent)
- e2b-dev/awesome-ai-agents (Landschaft)