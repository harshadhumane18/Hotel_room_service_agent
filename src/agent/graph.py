"""LangGraph agent implementation for hotel room service."""
from typing import Dict, Any, TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from dotenv import load_dotenv
import logging

from .nodes import AgentNodes
from .tools import AgentTools
from ..database.connection import DatabaseManager

load_dotenv()
logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """Agent state definition."""
    messages: list
    guest_id: str
    session_id: str
    extracted_info: Dict[str, Any]
    intent: str
    menu_results: list
    validation_results: list
    next_action: str
    issues: list
    agent_response: str
    order_created: bool
    order_id: str
    order_total: float


class HotelRoomServiceAgent:
    """Hotel Room Service Agent using LangGraph."""
    
    def __init__(self):
        """Initialize the agent with LLM and database."""
        # Initialize LLM
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is not set")
        
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=0.7
        )
        
        # Initialize database
        self.db = DatabaseManager()
        
        # Initialize tools
        self.tools = AgentTools(self.db)
        
        # Initialize nodes
        self.nodes = AgentNodes(self.db, self.llm, self.tools)
        
        # Build graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state graph."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("process_input", self.nodes.process_user_input)
        workflow.add_node("search_menu", self.nodes.search_and_validate_menu)
        workflow.add_node("determine_action", self.nodes.determine_next_action)
        workflow.add_node("generate_response", self.nodes.generate_response)
        workflow.add_node("create_order", self.nodes.create_order)
        
        # Set entry point
        workflow.set_entry_point("process_input")
        
        # Add edges
        workflow.add_edge("process_input", "search_menu")
        workflow.add_edge("search_menu", "determine_action")
        workflow.add_edge("determine_action", "generate_response")
        
        # Conditional edge: create order if confirmed
        workflow.add_conditional_edges(
            "generate_response",
            self._should_create_order,
            {
                "create": "create_order",
                "end": END
            }
        )
        
        workflow.add_edge("create_order", END)
        
        return workflow.compile()
    
    def _should_create_order(self, state: Dict[str, Any]) -> str:
        """Determine if order should be created."""
        # For now, we'll handle order creation in the response generation
        # In a real system, this would check if user confirmed
        return "end"
    
    def process_message(
        self, 
        user_message: str, 
        guest_id: str, 
        session_id: str = None
    ) -> Dict[str, Any]:
        """Process a user message and return agent response.
        
        Args:
            user_message: User's message
            guest_id: Guest ID
            session_id: Optional session ID
            
        Returns:
            Dictionary with agent response and status
        """
        try:
            # Get or create session
            session = self.db.get_or_create_session(guest_id, session_id)
            session_id = session["session_id"]
            
            # Prepare initial state
            initial_state = {
                "messages": [type('obj', (object,), {"content": user_message})()],
                "guest_id": guest_id,
                "session_id": session_id,
                "extracted_info": {},
                "intent": "",
                "menu_results": [],
                "validation_results": [],
                "next_action": "",
                "issues": [],
                "agent_response": "",
                "order_created": False,
                "order_id": "",
                "order_total": 0.0
            }
            
            # Run graph
            result = self.graph.invoke(initial_state)
            
            return {
                "response": result.get("agent_response", ""),
                "session_id": session_id,
                "order_created": result.get("order_created", False),
                "order_id": result.get("order_id"),
                "order_total": result.get("order_total")
            }
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return {
                "response": "I apologize, but I encountered an error. Please try again.",
                "session_id": session_id,
                "error": str(e)
            }
    
    def close(self):
        """Close database connection."""
        self.db.close()