"""Reflection Engine - Agenten können ihre eigenen Entscheidungen reflektieren"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Reflection:
    """Eine Reflexion eines Agenten"""
    agent_name: str
    timestamp: datetime = field(default_factory=datetime.now)
    prompt: str = ""
    response: str = ""
    score: float = 0.0  # 0-1, wie gut war die Entscheidung


class ReflectionEngine:
    """
    Reflexions-System das Agenten ermöglicht ihre Entscheidungen zu evaluieren
    und daraus zu lernen.
    
    Konzepte:
    - Nach jeder Aktion: War die Entscheidung gut?
    - Patterns erkennen in erfolgreichen/fehlgeschlagenen Aktionen
    - Selbst-Modifikation der Agent-Konfiguration basierend auf Reflexionen
    """
    
    def __init__(self, llm: Any = None):
        self.llm = llm
        self.reflections: list[Reflection] = []
        self.success_patterns: list[str] = []
        self.failure_patterns: list[str] = []
    
    async def reflect(
        self,
        agent: Any,
        action: str,
        result: Any,
        full_history: list[Any]
    ) -> Reflection:
        """
        Führt eine Reflexion durch nach einer Aktion
        """
        # Baue Prompt
        recent_history = "\n".join([
            f"- {a.agent_name}: {a.action_type}"
            for a in full_history[-5:]
        ])
        
        prompt = f"""
Reflektiere über die letzte Aktion:

Agent: {agent.config.name}
Aktion: {action}
Ergebnis: {result}

Letzte Aktionen:
{recent_history}

Bewerte diese Aktion (0-1):
- 1.0 = Sehr gut, die Aufgabe wurde vorangebracht
- 0.5 = Neutral, weder gut noch schlecht
- 0.0 = Schlecht, die Aufgabe wurde nicht vorangebracht oder verschlechtert

Antworte im Format:
Score: 0.X
Begründung: ...
"""
        
        if self.llm:
            response = await self.llm.chat(prompt)
            
            # Parse Score
            score = 0.5  # Default
            try:
                for line in response.split("\n"):
                    if line.startswith("Score:"):
                        score = float(line.split(":")[1].strip())
            except:
                pass
            
            reflection = Reflection(
                agent_name=agent.config.name,
                prompt=prompt,
                response=response,
                score=score
            )
        else:
            # Ohne LLM: einfache Heuristik
            success = "abgeschlossen" in str(result).lower() or "erfolg" in str(result).lower()
            score = 0.9 if success else 0.5
            
            reflection = Reflection(
                agent_name=agent.config.name,
                prompt=prompt,
                response="Automatische Bewertung",
                score=score
            )
        
        self.reflections.append(reflection)
        
        # Update Patterns
        if score > 0.7:
            self.success_patterns.append(f"{agent.config.name}: {action}")
        elif score < 0.4:
            self.failure_patterns.append(f"{agent.config.name}: {action}")
        
        return reflection
    
    def get_reflections(self) -> list[Reflection]:
        """Alle Reflexionen zurückgeben"""
        return self.reflections
    
    def get_average_score(self, agent_name: str = None) -> float:
        """Durchschnittlicher Score für einen Agenten oder alle"""
        relevant = self.reflections
        if agent_name:
            relevant = [r for r in self.reflections if r.agent_name == agent_name]
        
        if not relevant:
            return 0.5
        
        return sum(r.score for r in relevant) / len(relevant)
    
    def get_suggestions(self) -> list[str]:
        """Generiere Vorschläge zur Verbesserung basierend auf Patterns"""
        suggestions = []
        
        if len(self.failure_patterns) > len(self.success_patterns):
            suggestions.append("Mehr Aktionen fehlgeschlagen als erfolgreich. Erwäge andere Strategie.")
        
        low_score_agents = [
            r.agent_name for r in self.reflections
            if r.score < 0.4
        ]
        if low_score_agents:
            suggestions.append(f"Niedrige Scores bei: {set(low_score_agents)}")
        
        return suggestions
    
    def analyze(self) -> dict[str, Any]:
        """Gesamtanalyse der Reflexionen"""
        return {
            "total_reflections": len(self.reflections),
            "average_score": self.get_average_score(),
            "success_patterns": self.success_patterns[-10:],
            "failure_patterns": self.failure_patterns[-10:],
            "suggestions": self.get_suggestions()
        }