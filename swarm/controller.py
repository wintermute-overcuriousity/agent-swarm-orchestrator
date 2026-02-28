"""LLM-basierter Controller für dynamische Agent-Koordination"""

import json
from typing import Any
from .agent import Agent, AgentAction


class LLMBasedController:
    """
    Ein Controller der mittels LLM entscheidet:
    1. Welcher Agent als nächstes handeln soll
    2. Welche Aktion dieser Agent ausführen soll
    """
    
    def __init__(self, llm: Any):
        self.llm = llm
    
    async def decide_next_action(
        self,
        agents: list[Agent],
        task: str,
        history: list[AgentAction]
    ) -> dict[str, Any]:
        """
        Entscheidet die nächste Aktion basierend auf:
        - Task-Beschreibung
        - Verfügbare Agenten
        - Bisherige Aktionen
        """
        
        # Baue Context für LLM
        agent_descriptions = "\n".join([
            f"- {a.config.name}: {a.config.description}"
            for a in agents
        ])
        
        history_str = "\n".join([
            f"[{a.timestamp.isoformat()}] {a.agent_name} ({a.action_type}): {a.content}"
            for a in history[-10:]  # Letzte 10 Aktionen
        ])
        
        prompt = f"""
Du bist ein Orchestrator für eine Gruppe von Agenten.

Task: {task}

Verfügbare Agenten:
{agent_descriptions}

Bisherige Aktionen:
{history_str}

Entscheide die nächste Aktion. Antworte im JSON-Format:
{{
    "next_agent": "name des Agenten",
    "action": "think|tool|respond",
    "reasoning": "warum du dich entschieden hast",
    "tool": "tool_name (nur wenn action=tool)",
    "args": {{}} (Argumente für Tool, nur wenn action=tool),
    "message": "Nachricht (nur wenn action=respond)"
}}

Wähle weise. Wenn die Aufgabe abgeschlossen ist, antworte mit:
{{"next_agent": "NONE", "action": "respond", "message": "Aufgabe abgeschlossen."}}
"""
        
        response = await self.llm.chat(prompt)
        
        # Parse JSON
        try:
            decision = json.loads(response)
            return decision
        except json.JSONDecodeError:
            # Fallback: versuche zu extrahieren
            return {
                "next_agent": agents[0].config.name if agents else "NONE",
                "action": "respond",
                "message": "Entscheidung konnte nicht geparst werden: " + response[:100]
            }
    
    async def should_continue(
        self,
        task: str,
        history: list[AgentAction],
        max_iterations: int = 20
    ) -> bool:
        """
        Entscheidet ob der Swarm weiterlaufen soll
        """
        if len(history) >= max_iterations:
            return False
        
        # Check für explizite Beendigung
        recent = [a for a in history if a.action_type == "respond"]
        if recent and "abgeschlossen" in str(recent[-1].content).lower():
            return False
        
        return True