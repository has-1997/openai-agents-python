# homework_workflow.py

# 1)  Load variables from .env.local in the root directory to access the OPENAI_API_KEY
from dotenv import load_dotenv
from pathlib import Path

root_dir = Path(__file__).parent.parent
load_dotenv(root_dir / ".env.local")

# 2) Imports from the Agents SDK + Pydantic + asyncio
from agents import Agent, Runner, InputGuardrail, GuardrailFunctionOutput
from agents.exceptions import InputGuardrailTripwireTriggered
from pydantic import BaseModel
import asyncio

# 3) Pydantic model describing the guardrail agent's structured output
class HomeworkOutput(BaseModel):
    is_homework: bool  # True if the question is homework-related
    reasoning: str  # The agent's explanation of why

model_name = "gpt-5-nano-2025-08-07"

# 4) Guardrail agent: checks if the user is asking about homework
guardrail_agent = Agent(
    name="Guardrail check",
    instructions="Check if the user is asking about homework. If the question is not about math, science, or history homework, do not answer the question.",
    output_type=HomeworkOutput,
    model=model_name,
)

# 5) Math tutor specialist agent
math_tutor_agent = Agent(
    name="Math Tutor",
    handoff_description="Specialist agent for math questions",
    instructions=(
        "You provide help with math problems. "
        "Explain your reasoning at each step and include examples."
    ),
    model=model_name,
)

# 6) History tutor specialist agent
history_tutor_agent = Agent(
    name="History Tutor",
    handoff_description="Specialist agent for historical questions",
    instructions=(
        "You provide assistance with historical queries. "
        "Explain important events and context clearly."
    ),
    model=model_name,
)

science_tutor_agent = Agent(
    name="Science Tutor",
    handoff_description="Specialist agent for science questions",
    instructions=(
        "You provide assistance with science queries. "
        "Explain important concepts and context clearly."
    ),
    model=model_name,
)

# 7) Guardrail function: runs the guardrail agent before the main agent
async def homework_guardrail(ctx, agent, input_data):
    # Run the guardrail agent with the same context and the user input
    result = await Runner.run(guardrail_agent, input_data, context=ctx.context)

    # Parse the structured output into HomeworkOutput
    final_output = result.final_output_as(HomeworkOutput)

    # tripwire_triggered=True means "block this input"
    return GuardrailFunctionOutput(
        output_info=final_output,
        tripwire_triggered=not final_output.is_homework,
    )

# 8) Triage agent: uses handoffs + the input guardrail
triage_agent = Agent(
    name="Triage Agent",
    instructions="You determine which agent to use based on the user's homework question.",
    handoffs=[math_tutor_agent, history_tutor_agent, science_tutor_agent],
    input_guardrails=[
        InputGuardrail(guardrail_function=homework_guardrail),
    ],
)

# 9) Orchestration: run two questions through the triage agent
async def main():
    # Example 1: History homework question
    try:
        result = await Runner.run(
            triage_agent, "Help me understand inflation for my economics homework"
        )
        print("History question result:\n")
        print(result.final_output)
    except InputGuardrailTripwireTriggered as e:
        print("Guardrail blocked this input:", e)

    print("\n" + "=" * 60 + "\n")

    # Example 2: Math homework question
    try:
        result = await Runner.run(triage_agent, "What is 9*9? this is a math homework question")
        print("Math question result:\n")
        print(result.final_output)
    except InputGuardrailTripwireTriggered as e:
        print("Guardrail blocked this input:", e)

    print("\n" + "=" * 60 + "\n")

    # Example 3: Non-homework question
    try:
        result = await Runner.run(triage_agent, "What is the meaning of life? this is a non-homework question")
        print("Non-homework question result:\n")
        print(result.final_output)
    except InputGuardrailTripwireTriggered as e:
        print("Guardrail blocked this input:", e)

    print("\n" + "=" * 60 + "\n")

    # Example 4: Science homework question
    try:
        result = await Runner.run(triage_agent, "What is the speed of light? this is a science homework question")
        print("Science question result:\n")
        print(result.final_output)
    except InputGuardrailTripwireTriggered as e:
        print("Guardrail blocked this input:", e)

# 10) Run the async main() when executed as a script
if __name__ == "__main__":
    asyncio.run(main())
