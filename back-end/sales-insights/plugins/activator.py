import logging
import json
# from plugins.MetadataPlugin import MetadataPlugin
from plugins.strategizer import strategizerAgent
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.contents.chat_history import ChatHistory
from semantic_kernel.functions.kernel_function_decorator import kernel_function
from prompts.activator_prompt import activator_prompt

class ActivatorPlugin:
    def __init__(self, kernel):
        self.agent = ChatCompletionAgent(
            kernel=kernel,
            name="activator_agent",
            instructions=activator_prompt
        )


    @kernel_function(
        name="activator_plugin",
        description="Generate next steps, draft outreach messages, or create activation tasks."
    )

    async def run(self, clarified_query: str, rows: list[dict]) -> dict:
        rows_json = json.dumps(rows, indent=2)
        
        message = f"""
        Here's the context you need:
        USER_QUERY: {clarified_query}
        ROWS: {rows_json}
        """
        final_response = ""
        async for resp in self.agent.invoke(message):
            if resp.content:
                final_response = resp.content
     
        return str(final_response).strip()
        