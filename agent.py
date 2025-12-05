import os
from google.adk.agents import LoopAgent, LlmAgent, SequentialAgent
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# --- Constants ---
GEMINI_MODEL = "gemini-2.0-flash"
STATE_CURRENT_DOC = "current_document"
STATE_CRITICISM = "criticism"
COMPLETION_PHRASE = "No major issues found."

# --- Tool Definition ---
def exit_loop(tool_context: ToolContext):
    """Call this function ONLY when the critique indicates no further changes are needed."""
    print(f" [Tool Call] exit_loop triggered by {tool_context.agent_name}")
    tool_context.actions.escalate = True
    return {}

def create_article_pipeline(model_name=GEMINI_MODEL):
    # STEP 1: Initial Writer Agent
    initial_writer_agent = LlmAgent(
        name="InitialWriterAgent",
        model=model_name,
        include_contents='none',
        instruction="""You are a Professional LinkedIn Article Writer. 
Write the *first draft* of a LinkedIn article based on the topic provided in the user's message.
Output *only* the article text. Do not add introductions or explanations.""",
        description="Writes the initial article draft.",
        output_key=STATE_CURRENT_DOC
    )
    # STEP 2a: Critic Agent
    critic_agent = LlmAgent(
        name="CriticAgent",
        model=model_name,
        include_contents='none',
        instruction=f"""You are an Expert Editor reviewing a LinkedIn article.
**Document to Review:**
```
{{{{current_document}}}}
```
**Task:** Review the document for engagement, professional tone, and clarity.
IF you identify clear ways to improve it: Provide specific suggestions.
ELSE IF the document is good: Respond *exactly* with "{COMPLETION_PHRASE}".
Output only the critique OR the exact completion phrase.""",
        description="Reviews the draft, providing critique or signaling completion.",
        output_key=STATE_CRITICISM
    )

    # STEP 2b: Refiner Agent
    refiner_agent = LlmAgent(
        name="RefinerAgent",
        model=model_name,
        include_contents='none',
        instruction=f"""You are a Writer refining an article based on feedback.
**Current Document:**
```
{{{{current_document}}}}
```
**Critique:** {{{{criticism}}}}
**Task:**
IF the critique is exactly "{COMPLETION_PHRASE}": Call 'exit_loop'.
ELSE: Apply the suggestions to improve the document. Output *only* the refined text.""",
        description="Refines the document or calls exit_loop.",
        tools=[exit_loop],
        output_key=STATE_CURRENT_DOC
    )

    # STEP 2: Refinement Loop
    refinement_loop = LoopAgent(
        name="RefinementLoop",
        sub_agents=[critic_agent, refiner_agent],
        max_iterations=3
    )
 
    # STEP 3: Overall Pipeline
    
    root_agent = SequentialAgent(
        name="ArticlePipeline",
        sub_agents=[initial_writer_agent, refinement_loop],
        description="Generates and refines a LinkedIn article."
    )
    return root_agent

# Create the agent instance for ADK Web discovery
# This variable name 'agent' (or any Agent instance) will be picked up by 'adk web'
root_agent = create_article_pipeline()
