"""LangGraph agent nodes for hotel room service."""
from typing import Dict, Any, List
import json
import re
import logging
from datetime import datetime
 
logger = logging.getLogger(__name__)
 
import re
 
def _extract_json_block(raw_text: str) -> str:
    """Find the first JSON object in the LLM output."""
    raw = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.DOTALL)
    if fence_match:
        return fence_match.group(1)
    brace_match = re.search(r"(\{.*\})", raw, re.DOTALL)
    if brace_match:
        return brace_match.group(1)
    raise ValueError("No JSON object detected in LLM output.")
 
    
 
class AgentNodes:
    """Agent nodes for processing conversation flow."""
    
    def __init__(self, db_manager, llm, tools):
        """Initialize nodes with dependencies."""
        self.db = db_manager
        self.llm = llm
        self.tools = tools
    
    def process_user_input(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Process user input and extract intent.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with extracted information
        """
        user_message = state.get("messages", [])[-1].content if state.get("messages") else ""
        session_id = state.get("session_id")
        guest_id = state.get("guest_id")
        
        logger.info(f"Processing user input: {user_message[:100]}")
        
        # Get conversation history
        history = self.db.get_session_history(session_id)
        context_str = "\n".join([
            f"{msg.get('role', 'user')}: {msg.get('content', '')}"
            for msg in history[-10:]  # Last 5 messages for context
        ])
        
        # Extract intent using LLM
        prompt = f"""You are a hotel room service agent. Analyze the guest's message and extract the following information:
 
Guest Message: {user_message}
Previous Context: {context_str}
 
Extract and return ONLY a JSON object with these fields:
- intent: "order", "question", "modify_order", "cancel_order", "other"
- mentioned_items: list of food items mentioned
- quantities: list of quantities mentioned (or null)
- dietary_requests: any dietary preferences mentioned
- special_instructions: any special instructions
- needs_clarification: boolean, true if the message is ambiguous
 
Return ONLY valid JSON, no additional text.
 
Example response:
{{"intent": "order", "mentioned_items": ["breakfast", "coffee"], "quantities": [1, 2], "dietary_requests": "vegetarian", "special_instructions": "no bacon", "needs_clarification": false}}
"""
        
        try:
            response = self.llm.invoke(prompt)
            json_payload = _extract_json_block(response.content)
            extracted = json.loads(json_payload)
            
            # Update state
            state["extracted_info"] = extracted
            state["intent"] = extracted.get("intent", "other")
            
            # Save message to session
            self.db.add_message_to_session(session_id, "user", user_message)
            
            return state
        except Exception as e:
            logger.error(f"Error processing user input: {e}")
            state["extracted_info"] = {
                "intent": "other",
                "mentioned_items": [],
                "needs_clarification": True
            }
            return state
    
    def search_and_validate_menu(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Search menu items and validate availability.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with menu items and validation results
        """
        extracted = state.get("extracted_info", {})
        mentioned_items = extracted.get("mentioned_items", [])
        guest_id = state.get("guest_id")
        
        if not mentioned_items:
            state["menu_results"] = []
            return state
        
        menu_matches = []
        validation_results = []
        
        # Get guest profile
        guest_profile = self.tools.get_guest_info(guest_id) or {}
        
        for item_query in mentioned_items:
            # Search menu
            matches = self.tools.search_menu(item_query)
            if matches:
                for match in matches:
                    menu_item = match
                    
                    # Validate availability
                    availability = self.tools.check_availability(
                        menu_item["item_id"],
                        extracted.get("quantities", [1])[0] if extracted.get("quantities") else 1
                    )
                    
                    # Check time restrictions
                    time_check = self.tools.check_time_restriction(menu_item)
                    
                    # Check dietary conflicts
                    dietary_check = self.tools.check_dietary_conflict(menu_item, guest_profile)
                    
                    menu_matches.append(menu_item)
                    validation_results.append({
                        "menu_item_id": menu_item["item_id"],
                        "availability": availability,
                        "time_restriction": time_check,
                        "dietary_conflict": dietary_check
                    })
        
        state["menu_results"] = menu_matches
        state["validation_results"] = validation_results
        
        return state
    
    def determine_next_action(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Determine next action based on validation results.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with next action
        """
        extracted = state.get("extracted_info", {})
        validation_results = state.get("validation_results", [])
        menu_results = state.get("menu_results", [])
        
        # Check if clarification is needed
        if extracted.get("needs_clarification") or not menu_results:
            state["next_action"] = "clarify"
            return state
        
        # Check for issues
        issues = []
        for validation in validation_results:
            if not validation.get("availability", {}).get("available"):
                issues.append(f"Item not available: {validation.get('availability', {}).get('reason', '')}")
            if not validation.get("time_restriction", {}).get("available"):
                issues.append(f"Time restriction: {validation.get('time_restriction', {}).get('reason', '')}")
            if validation.get("dietary_conflict", {}).get("conflict"):
                issues.append(f"Dietary conflict: {validation.get('dietary_conflict', {}).get('reason', '')}")
        
        if issues:
            state["next_action"] = "inform_issues"
            state["issues"] = issues
        else:
            state["next_action"] = "confirm_order"
        
        return state
    
    def generate_response(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate agent response based on state.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with agent response
        """
        session_id = state.get("session_id")
        guest_id = state.get("guest_id")
        next_action = state.get("next_action", "clarify")
        extracted = state.get("extracted_info", {})
        menu_results = state.get("menu_results", [])
        issues = state.get("issues", [])
        
        # Get guest info
        guest_profile = self.tools.get_guest_info(guest_id) or {}
        guest_name = guest_profile.get("name", "Guest")
        
        # Build context for LLM
        history = self.db.get_session_history(session_id)
        context_str = "\n".join([
            f"{msg.get('role', 'user')}: {msg.get('content', '')}"
            for msg in history[-10:]
        ])
        
        menu_info = ""
        if menu_results:
            menu_info = "\n".join([
                f"- {item['name']} (${item['price']}): {item['description']}"
                for item in menu_results[:3]
            ])
        
        # Generate response based on action
        if next_action == "clarify":
            prompt = f"""You are a friendly hotel room service agent. The guest's message was unclear or ambiguous.
 
Guest Message: {extracted}
Conversation History: {context_str}
 
Generate a helpful, concise response asking for clarification. Be friendly and specific about what information you need.
Keep response under 100 words.
"""
        elif next_action == "inform_issues":
            prompt = f"""You are a friendly hotel room service agent. There are issues with the guest's order.
 
Guest: {guest_name}
Issues: {'; '.join(issues)}
Menu Items Found: {menu_info}
 
Generate a helpful, empathetic response informing the guest about the issues and suggesting alternatives if possible.
Keep response under 150 words.
"""
        elif next_action == "confirm_order":
            prompt = f"""You are a friendly hotel room service agent. Confirm the guest's order.
 
Guest: {guest_name}
Menu Items: {menu_info}
Quantities: {extracted.get('quantities', [1])}
Special Instructions: {extracted.get('special_instructions', 'None')}
 
Generate a friendly order confirmation message summarizing the order and asking for final confirmation.
Calculate the total price. Keep response under 150 words.
"""
        else:
            prompt = f"""You are a friendly hotel room service agent. Respond to the guest naturally.
 
Guest: {guest_name}
Message: {extracted}
Context: {context_str}
 
Generate a helpful, concise response.
Keep response under 100 words.
"""
        
        try:
            response = self.llm.invoke(prompt)
            agent_message = response.content.strip()
            
            # Save agent message to session
            self.db.add_message_to_session(session_id, "assistant", agent_message)
            
            state["agent_response"] = agent_message
            return state
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            state["agent_response"] = "I apologize, but I'm having trouble processing your request. Could you please rephrase?"
            return state
    
    def create_order(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Create order in database.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with order confirmation
        """
        guest_id = state.get("guest_id")
        menu_results = state.get("menu_results", [])
        extracted = state.get("extracted_info", {})
        
        # Build order items
        order_items = []
        quantities = extracted.get("quantities", [1] * len(menu_results))
        
        for idx, menu_item in enumerate(menu_results):
            quantity = quantities[idx] if idx < len(quantities) else 1
            order_items.append({
                "menu_item_id": menu_item["item_id"],
                "quantity": quantity,
                "special_instructions": extracted.get("special_instructions")
            })
        
        # Calculate total
        total = self.tools.calculate_order_total(order_items)
        
        # Create order
        order_data = {
            "order_id": f"ORD_{guest_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "guest_id": guest_id,
            "items": order_items,
            "total_amount": total,
            "status": "pending",
            "special_instructions": extracted.get("special_instructions")
        }
        
        order_id = self.db.create_order(order_data)
        
        if order_id:
            # Update inventory
            for item in order_items:
                self.db.update_inventory(item["menu_item_id"], item["quantity"])
            
            state["order_created"] = True
            state["order_id"] = order_data["order_id"]
            state["order_total"] = total
        
        return state