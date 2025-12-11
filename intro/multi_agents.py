# multi_agents.py

# 1) Load environment variables from .env (includes OPENAI_API_KEY)
from dotenv import load_dotenv
from pathlib import Path

# 2) Import Agent + Runner from the Agents SDK and asyncio for async code
from agents import Agent, Runner
import asyncio

# 3) Load variables from .env.local in the root directory
# Get the root directory (one level up from this script's directory)
root_dir = Path(__file__).parent.parent
load_dotenv(root_dir / ".env.local")

# 4) Specialist agent for history questions
history_agent = Agent(
    name="History Tutor",
    handoff_description="Specialist agent for historical questions",
    instructions="You provide assistance with historical queries. Explain important events and context clearly. If the question is not about history, do not answer the question.",
)

# 5) Specialist agent for math questions
math_agent = Agent(
    name="Math Tutor",
    handoff_description="Specialist agent for mathematical questions",
    instructions="You provide help with math problems. Explain your reasoning at each step and include examples. If the question is not about math, do not answer the question.",
)

# 6) Triage agent that decides which specialist to hand off to
triage_agent = Agent(
    name="Triage Agent",
    instructions="You determine which agent to use based on the user's question. If the question is about math, hand off to the math agent. If the question is not about math, hand off to the history agent.",
    handoffs=[math_agent],
)

# 7) Async main() that runs the triage agent once
async def main():
    result = await Runner.run(triage_agent, "What is the cause of the The Great Depression?")
    print("Final answer from routed agent:\n")
    print(result.final_output)

# 8) This runs main() when we execute `python multi_agents.py`
if __name__ == "__main__":
    asyncio.run(main())