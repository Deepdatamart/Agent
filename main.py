import os
import asyncio
from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner
from agents import create_article_pipeline, STATE_CURRENT_DOC
from google.genai import types

load_dotenv()

def main():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY not found in environment variables.")
        return
    # print(f"API Key found: {api_key[:4]}...")
    
    # Explicitly set it for google.genai if needed (though it should auto-detect)
    os.environ["GOOGLE_API_KEY"] = api_key

    topic_file = "topic.txt"
    output_dir = "articles"
    output_file = os.path.join(output_dir, "article.txt")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    if not os.path.exists(topic_file):
        print(f"Error: {topic_file} not found.")
        return

    with open(topic_file, "r") as f:
        topic = f.read().strip()

    print(f"Topic: {topic}")
    
    # Initialize Pipeline
    # Initialize Pipeline
    agent = create_article_pipeline()
    runner = InMemoryRunner(agent=agent)
    # Force runner to use 'agents' app name to match the agent and session
    runner.app_name = "agents"
    
    # Run Pipeline
    print("Starting article generation pipeline...")
    
    async def run_pipeline():
        # Create Session Asynchronously
        session = await runner.session_service.create_session(
            app_name="agents",
            user_id="user_default",
            state={"initial_topic": topic}
        )

        # Consume events
        # We need to send a message to start the execution
        start_message = types.Content(parts=[types.Part(text="Start")])
        async for event in runner.run_async(user_id="user_default", session_id=session.id, new_message=start_message):
            pass
        
        # Get final state from session
        final_session = await runner.session_service.get_session(
            app_name="agents",
            user_id="user_default",
            session_id=session.id
        )
        return final_session.state

    final_state = asyncio.run(run_pipeline())

    final_state = asyncio.run(run_pipeline())
    
    # Extract Result
    if STATE_CURRENT_DOC in final_state:
        final_article = final_state[STATE_CURRENT_DOC]
        with open(output_file, "w") as f:
            f.write(final_article)
        print(f"Final article saved to {output_file}")
    else:
        print("Error: Could not find final article in state.")

if __name__ == "__main__":
    main()
