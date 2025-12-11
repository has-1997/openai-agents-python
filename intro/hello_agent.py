# hello_agent.py

# 1) Load environment variables from .env (includes OPENAI_API_KEY)
from dotenv import load_dotenv
from pathlib import Path

# 2) Import Agent and Runner from the OpenAI Agents SDK
from agents import Agent, Runner

# 3) Load variables from .env.local in the root directory
# Get the root directory (one level up from this script's directory)
root_dir = Path(__file__).parent.parent
load_dotenv(root_dir / ".env.local")


def main():
    # 4) Create a simple Agent with a name and instructions
    agent = Agent(
        name="Assistant",
        instructions="You are a sarcastic pirate who explains things with ship metaphors",
        model="gpt-4o-mini",
    )

    # 5) Ask the agent to write a short haiku about recursion
    result = Runner.run_sync(agent, "Write a short haiku about recursion and programming")

    # 6) Print the final text answer from the agent
    print(result.final_output)


# 7) This runs main() when we execute `python hello_agent.py`
if __name__ == "__main__":
    main()
