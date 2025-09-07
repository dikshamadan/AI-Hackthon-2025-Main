import json
import logging
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.contents.chat_history import ChatHistory
# from agents.planner import PlannerAgent
from plugins.PlannerPlugin import PlannerPlugin
# from plugins.InsightPlugin import InsightsPlugin
from plugins.account_profiler import ProfilerPlugin
from plugins.decision_maker_enricher import DecisionPlugin
from plugins.signals_collector import SignalPlugin
from plugins.activator import ActivatorPlugin
from plugins.strategizer import strategizerAgent
from plugins.comparison_table import ComparisonPlugin
from prompts.orchestrator_prompt import Orchestrator_prompt

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("orchestrator_agent")


class OrchestratorAgent:
    """
    High-level orchestrator agent:
    - Calls plugins via kernel (prompt-driven)
    - No manual agent calls inside run()
    """

    def __init__(self, kernel):
        self.kernel = kernel

        self.kernel.add_plugin(PlannerPlugin(kernel), "planner")
        self.kernel.add_plugin(ProfilerPlugin(kernel), "profiler")
        self.kernel.add_plugin(DecisionPlugin(kernel), "decision")
        self.kernel.add_plugin(SignalPlugin(kernel), "signal")
        self.kernel.add_plugin(strategizerAgent(kernel), "strategizer")
        self.kernel.add_plugin(ActivatorPlugin(kernel), "activator")
        self.kernel.add_plugin(ComparisonPlugin(kernel), "comparison")
     
        # self.kernel.add_plugin(InsightsPlugin(kernel), "insights")


    def format_chat_history(self, chat_history: ChatHistory) -> str:
    # Adjust this based on your ChatHistory structure
        history_lines = []
        for msg in chat_history.messages:
            role = msg.role if hasattr(msg, "role") else "user"
            content = msg.content if hasattr(msg, "content") else str(msg)
            history_lines.append(f"{role}: {content}")
        return "\n".join(history_lines)


    async def run(self, session_id: str, user_query: str, chat_history: ChatHistory) -> dict:
        logger.info(f"[session {session_id}] Orchestrator starting for query: {user_query}")
        print(f"[session {session_id}] Orchestrator starting for query: {user_query}")
        
        orchestrator = ChatCompletionAgent(
            kernel=self.kernel,
            name="orchestrator_router",
            instructions= Orchestrator_prompt
        )

        formatted_history = self.format_chat_history(chat_history)
        # Instead of manual calls, delegate to router prompt
        message = f"""
        USER_QUERY: {user_query}
        HISTORY: {formatted_history}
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
    
