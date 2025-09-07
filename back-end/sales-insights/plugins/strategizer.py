import logging
import json
from semantic_kernel.contents.chat_history import ChatHistory
from plugins.account_profiler import ProfilerPlugin
from plugins.decision_maker_enricher import DecisionPlugin
from plugins.signals_collector import SignalPlugin
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.functions.kernel_function_decorator import kernel_function
from prompts.strategizer_prompt import strategizer_prompt

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("strategizer_agent")


class strategizerAgent:
    """
    High-level orchestrator agent:
    - Calls plugins via kernel (prompt-driven)
    - No manual agent calls inside run()
    """

    def __init__(self, kernel):
        self.kernel = kernel

        self.kernel.add_plugin(ProfilerPlugin(kernel), "profiler")
        self.kernel.add_plugin(DecisionPlugin(kernel), "decision")
        self.kernel.add_plugin(SignalPlugin(kernel), "signal")
        # self.kernel.add_plugin(InsightsPlugin(kernel), "insights")

    async def run(self, session_id: str, user_query: str, chat_history: ChatHistory) -> dict:
        logger.info(f"[session {session_id}] Strategizer starting for query: {user_query}")
        print(f"[session {session_id}] Strategizer starting for query: {user_query}")

        orchestrator = ChatCompletionAgent(
            kernel=self.kernel,
            name="strategizer_router",
            instructions= strategizer_prompt
        )

        # Instead of manual calls, delegate to router prompt
        message = f"""
        USER_QUERY: {user_query}
        HISTORY: {chat_history}
        """

        print("Orchestrator message:", message)

        final_response = ""
        try:
            async for resp in orchestrator.invoke(message):
                if resp.content:
                    final_response = resp.content
                    logger.info(f"[session {session_id}] Orchestrator final response: {final_response}")
        except Exception as e:
            logger.error(f"Orchestrator router failed: {e}", exc_info=True)
            return {"reply": "Something went wrong while processing your request."}
        
        return {"reply": str(final_response).strip()}