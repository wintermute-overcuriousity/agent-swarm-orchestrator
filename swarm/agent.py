"""Agent Base Class"""

from dataclasses import dataclass, field
from typing import Any, Callable
from datetime import datetime


@dataclass
class AgentConfig:
    """Konfiguration für einen Agenten"""
    name: str
    description: str
    system_prompt: str
    tools: list[Callable] = field(default_factory=list)
    max_iterations: int = 10


@dataclass
class AgentAction:
    """Eine Aktion die ein Agent ausgeführt hat"""
    agent_name: str
    action_type: str  # "think", "tool", "respond"
    content: Any
    timestamp: datetime = field(default_factory=datetime.now)


class Agent:
    """Basis-Agent mit Tool-Execution"""
    
    def __init__(self, config: AgentConfig, llm: Any):
        self.config = config
        self.llm = llm
        self.action_history: list[AgentAction] = []
        self.iterations = 0
    
    async def think(self, context: str) -> str:
        """Agent denkt über eine Situation nach"""
        prompt = f"""
{self.config.system_prompt}

Kontext: {context}

Actions so far: {len(self.action_history)}
"""
        response = await self.llm.chat(prompt)
        
        action = AgentAction(
            agent_name=self.config.name,
            action_type="think",
            content=response
        )
        self.action_history.append(action)
        return response
    
    async def act(self, action: str, **kwargs) -> Any:
        """Agent führt eine Aktion aus"""
        self.iterations += 1
        
        if action == "tool":
            tool_name = kwargs.get("tool")
            tool_args = kwargs.get("args", {})
            
            # Finde und führe Tool aus
            for tool in self.config.tools:
                if hasattr(tool, "__name__") and tool.__name__ == tool_name:
                    result = await tool(**tool_args)
                    break
            else:
                result = f"Tool {tool_name} not found"
        
        elif action == "respond":
            result = kwargs.get("message", "")
        
        else:
            result = f"Unknown action: {action}"
        
        agent_action = AgentAction(
            agent_name=self.config.name,
            action_type=action,
            content=result
        )
        self.action_history.append(agent_action)
        return result
    
    def get_history(self) -> list[AgentAction]:
        """Gibt die Action-History zurück"""
        return self.action_history
    
    def reset(self):
        """Setzt Agent zurück"""
        self.action_history.clear()
        self.iterations = 0