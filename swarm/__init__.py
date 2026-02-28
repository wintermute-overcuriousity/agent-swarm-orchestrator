"""Agent Swarm Orchestrator - Multi-Agent Framework mit LLM-basierter Koordination"""

from .agent import Agent, AgentConfig
from .controller import LLMBasedController
from .swarm import AgentSwarm
from .reflection import ReflectionEngine

__version__ = "0.1.0"
__all__ = [
    "Agent",
    "AgentConfig", 
    "LLMBasedController",
    "AgentSwarm",
    "ReflectionEngine",
]