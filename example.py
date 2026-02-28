"""Beispiel: Verwendung des Agent Swarms"""

import asyncio
from swarm import AgentSwarm, Agent, AgentConfig, LLMBasedController, ReflectionEngine


# Mock LLM
class MockLLM:
    async def chat(self, prompt: str) -> str:
        if "Entscheide" in prompt:
            return '{"next_agent": "worker", "action": "respond", "message": "Task abgeschlossen.", "reasoning": "Done"}'
        return "OK"


async def main():
    # Erstelle LLM
    llm = MockLLM()
    
    # Erstelle Agenten
    researcher = Agent(
        config=AgentConfig(
            name="researcher",
            description="Recherchiert Informationen",
            system_prompt="Du bist ein Researcher. Finde relevante Informationen.",
            max_iterations=5
        ),
        llm=llm
    )
    
    worker = Agent(
        config=AgentConfig(
            name="worker",
            description="Führt Aufgaben aus",
            system_prompt="Du bist ein Worker. Erledige die Aufgabe.",
            max_iterations=5
        ),
        llm=llm
    )
    
    # Erstelle Controller und Reflection
    controller = LLMBasedController(llm)
    reflection = ReflectionEngine(llm)
    
    # Erstelle Swarm
    swarm = AgentSwarm(
        agents=[researcher, worker],
        controller=controller,
        reflection=reflection,
        max_iterations=10
    )
    
    # Führe aus
    result = await swarm.run("Recherchiere Topic X und erstelle einen Bericht")
    
    print(f"Result: {result['result']}")
    print(f"Iterations: {result['iterations']}")
    print(f"Reflections: {result['reflections']}")
    
    # Analyse
    analysis = reflection.analyze()
    print(f"\nAnalysis: {analysis}")


if __name__ == "__main__":
    asyncio.run(main())