"""Mock LLM für Tests"""

import json
from typing import Any


class MockLLM:
    """Ein Mock-LLM das vordefinierte Antworten gibt"""
    
    def __init__(self, responses: dict[str, str] = None):
        self.responses = responses or {
            "decide": json.dumps({
                "next_agent": "researcher",
                "action": "respond",
                "reasoning": "Der Researcher soll die Aufgabe starten",
                "message": "Ich werde die Aufgabe analysieren."
            }),
            "think": "Ich denke nach...",
            "reflect": "Score: 0.8\nBegründung: Gute Entscheidung"
        }
        self.call_count = 0
    
    async def chat(self, prompt: str) -> str:
        self.call_count += 1
        
        # Simple routing basierend auf Prompt-Inhalt
        if "Entscheide die nächste Aktion" in prompt:
            return self.responses.get("decide", "{}")
        elif "Reflektiere" in prompt:
            return self.responses.get("reflect", "Score: 0.5")
        else:
            return self.responses.get("think", "Antwort...")


class LoggingLLM:
    """Ein LLM-Wrapper der alle Prompts und Responses logged"""
    
    def __init__(self, wrapped: Any):
        self.wrapped = wrapped
        self.log: list[dict] = []
    
    async def chat(self, prompt: str) -> str:
        response = await self.wrapped.chat(prompt)
        self.log.append({
            "prompt": prompt[:200],
            "response": response[:200]
        })
        return response