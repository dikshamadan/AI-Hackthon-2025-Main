import logging
import json
# from plugins.MetadataPlugin import MetadataPlugin
# from plugins.SqlQueryExecutionPlugin import SqlPlugin
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.functions.kernel_function_decorator import kernel_function
from prompts.signal_prompt import signal_prompt

class SignalPlugin:
    def __init__(self, kernel):
        self.agent = ChatCompletionAgent(
            kernel=kernel,
            name="signal_agent",
            instructions=signal_prompt
        )

    @kernel_function(
        name="signal_plugin",
        description="Gather company news, industry trends, and social media updates."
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
        



