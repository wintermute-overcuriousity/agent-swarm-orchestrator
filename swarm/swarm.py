"""AgentSwarm - Hauptkoordinator"""

import asyncio
from typing import Any
from .agent import Agent, AgentAction
from .controller import LLMBasedController
from .reflection import ReflectionEngine


class AgentSwarm:
    """
    Multi-Agent Swarm mit LLM-basierter Koordination
    
    Usage:
        swarm = AgentSwarm(agents=[agent1, agent2], controller=controller)
        result = await swarm.run("Erledige X")
    """
    
    def __init__(
        self,
        agents: list[Agent],
        controller: LLMBasedController,
        reflection: ReflectionEngine = None,
        max_iterations: int = 20
    ):
        self.agents = {a.config.name: a for a in agents}
        self.controller = controller
        self.reflection = reflection or ReflectionEngine()
        self.max_iterations = max_iterations
        self.global_history: list[AgentAction] = []
    
    async def run(self, task: str) -> dict[str, Any]:
        """
        Führt den Swarm für eine Aufgabe aus
        
        Returns:
            dict mit 'result', 'history', 'reflections'
        """
        iteration = 0
        
        while iteration < self.max_iterations:
            iteration += 1
            
            # LLM entscheidet nächste Aktion
            decision = await self.controller.decide_next_action(
                agents=list(self.agents.values()),
                task=task,
                history=self.global_history
            )
            
            # Prüfe auf Beendigung
            if decision.get("next_agent") == "NONE":
                return {
                    "result": decision.get("message", "Abgeschlossen"),
                    "iterations": iteration,
                    "history": self.global_history,
                    "reflections": self.reflection.get_reflections()
                }
            
            # Finde Agent
            agent_name = decision.get("next_agent")
            agent = self.agents.get(agent_name)
            
            if not agent:
                self.global_history.append(AgentAction(
                    agent_name="system",
                    action_type="error",
                    content=f"Agent nicht gefunden: {agent_name}"
                ))
                continue
            
            # Führe Aktion aus
            action_type = decision.get("action", "think")
            
            if action_type == "think":
                result = await agent.think(decision.get("reasoning", task))
            
            elif action_type == "tool":
                result = await agent.act(
                    "tool",
                    tool=decision.get("tool"),
                    args=decision.get("args", {})
                )
            
            elif action_type == "respond":
                result = await agent.act("respond", message=decision.get("message", ""))
            
            else:
                result = f"Unknown action: {action_type}"
            
            # Reflektion nach jeder Aktion
            if self.reflection:
                reflection = await self.reflection.reflect(
                    agent=agent,
                    action=action_type,
                    result=result,
                    full_history=self.global_history
                )
            
            # Prüfe ob weitergemacht werden soll
            if not await self.controller.should_continue(
                task=task,
                history=self.global_history,
                max_iterations=self.max_iterations
            ):
                break
        
        return {
            "result": "Max iterations reached",
            "iterations": iteration,
            "history": self.global_history,
            "reflections": self.reflection.get_reflections() if self.reflection else []
        }
    
    def get_agent(self, name: str) -> Agent:
        """Hole einen Agenten nach Namen"""
        return self.agents.get(name)
    
    def get_history(self) -> list[AgentAction]:
        """Gibt gesamte History zurück"""
        return self.global_history