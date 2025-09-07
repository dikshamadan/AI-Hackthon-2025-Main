import logging
import json
# from plugins.MetadataPlugin import MetadataPlugin
# from plugins.SqlQueryExecutionPlugin import SqlPlugin
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.functions.kernel_function_decorator import kernel_function
from prompts.comparison_prompt import comparison_prompt
import pandas as pd

class ComparisonPlugin:
    def __init__(self, kernel):
        self.agent = ChatCompletionAgent(
            kernel=kernel,
            name="comparison_agent",
            instructions=comparison_prompt
        )

    @kernel_function(
        name="comparison_plugin",
        description="Enrich company info with C-level executives, procurement heads, LinkedIn-style bios."
    )

    async def run(self, clarified_query: str, rows: list[dict]) -> dict:
        # rows_json = json.dumps(rows, indent=2)
        # print("RRRRRRRRR", rows_json)
        # message = f"""
        # Here's the context you need:
        # USER_QUERY: {clarified_query}
        # ROWS: {rows_json}
        # """
        # final_response = ""
        # async for resp in self.agent.invoke(message):
        #     if resp.content:
        #         final_response = resp.content
        #     print("DDDDDDDD", final_response)
        # return str(final_response).strip()
        df = pd.DataFrame(rows)

    # Pretty formatting (optional: reorder or highlight cols)
    # Example: ensure consistent column order
        df = df[[col for col in df.columns]]  
        print(f"User Query: {clarified_query}\n")
        print("Comparison Table:\n")
        print(df.to_markdown(index=False))
        markdown_table = df.to_markdown(index=False)  # Markdown table for console/LLM
        print("\n")
      
        # Generate summary (this could be dynamic)
        summary = f"🔎 Summary: Based on the query '{clarified_query}', {len(rows)} companies were compared across {len(df.columns)} attributes."
        print(summary)

        return markdown_table + summary
        