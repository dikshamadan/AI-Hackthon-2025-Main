import logging
import json
from plugins.MetadataPlugin import MetadataPlugin
from plugins.SqlQueryExecutionPlugin import SqlPlugin
from plugins.account_profiler import ProfilerPlugin
from plugins.decision_maker_enricher import DecisionPlugin
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.functions.kernel_function_decorator import kernel_function
from prompts.planner_prompt import PLANNER_PROMPT



logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("planner_agent")


class PlannerPlugin:
    """
    Middle-layer agent:
    - Registers plugins (Metadata + SQL execution)
    - Uses LLM (ChatCompletionAgent) to:
        → Inspect schema
        → Generate SQL if query is data-related
        → Execute query
    - Always returns consistent JSON:
      {
        "sql_query": "...",   # may be "" if not applicable
        "rows": [...],        # may be [] if not applicable
        "reply": "assistant-friendly response"
      }
    """

    def __init__(self, kernel):
        self.kernel = kernel

    @kernel_function(
        name="planner_plugin",
        description="Executes planning: schema inspection, SQL generation, execution."
    )
    async def run(self, user_question: str) -> dict:
        # Register plugins (safe even if already registered)
        self.kernel.add_plugin(MetadataPlugin(), "metadata")
        self.kernel.add_plugin(SqlPlugin(), "sql")
        # self.kernel.add_plugin(ProfilerPlugin(kernel=kernel_function), "profiler")
        # self.kernel.add_plugin(DecisionPlugin(kernel=kernel_function), "decision")
        
        # Initialize chat agent
        chat_agent = ChatCompletionAgent(
            kernel=self.kernel,
            name="sql_generation_and_execution_agent",
            instructions=PLANNER_PROMPT
        )
     
        print("WWWWW", SqlPlugin())
        message = f"USER_QUESTION: {user_question}"
        print("Message:", message)
        logger.info(f"Invoking planner agent with message: {message}")

        final_agent_response_content = ""
        print("CHATTT AGENTTT", chat_agent.invoke(message))
        try:

            async for agent_response in chat_agent.invoke(message):
                print("Agent response chunk:", agent_response.content)
                if agent_response.content:
                    final_agent_response_content = agent_response.content
                   
        except Exception as e:
            logger.error(f"Error during agent invocation: {e}", exc_info=True)
            return {
                "sql_query": "",
                "rows": [],
            }

        response_text = str(final_agent_response_content).strip()
        print("Final agent response:", response_text)

        # # parsed = json.loads(response_text)
        # print("Parsed JSON:", parsed)
        # print("PARSED SQL QUERY:", parsed.get("sql_query", ""))
        # # result = await self.kernel.invoke("sql", "execute_query", inputs={"sql": parsed.get("sql_query", "")})
        # print("BBBBBBB")

        # Always normalize fields
        # return {
        #     "sql_query": parsed.get("sql_query", ""),
        #     "rows": parsed.get("rows", []),
        # }
        # return {response_text}


        try:
            parsed = json.loads(response_text)
        
            return {
                "sql_query": parsed.get("sql_query", ""),
                "rows": parsed.get("rows", []),
                # "reply": parsed.get("reply", "")
            }
        except json.JSONDecodeError:
            print("BBBBBB except")
            logger.warning(f"Planner output not valid JSON: {response_text}")
           
            return {
                "sql_query": "",
                "rows": []
                # "reply": response_text  # fallback: return raw text
            }

