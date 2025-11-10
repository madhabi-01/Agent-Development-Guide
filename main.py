# main.py
"""
AI Tool Agent Implementation
Combining requirements from all documentation files
"""

import os
from typing import Dict, List, Any, Optional

# Attempt to import python-dotenv's load_dotenv. If it's not installed,
# provide a no-op fallback and print a helpful message so the demo can run
# without the package installed.
try:
    from dotenv import load_dotenv  # type: ignore
except Exception:
    def load_dotenv(*args, **kwargs):
        print("  python-dotenv not installed. Skipping .env loading."
              " To enable .env support install: pip install python-dotenv")

# Load environment variables from a .env file if python-dotenv is available
load_dotenv()

class AIToolAgent:
    """
    Main AI Tool Agent class implementing requirements from the documentation
    """
    
    def __init__(self):
        self.llm = None
        self.tools = []
        self.memory = {}
        self.agent_patterns = {
            'cot': self.chain_of_thought,
            'react': self.react_pattern,
            'tot': self.tree_of_thought,
            'self_consistency': self.self_consistency
        }
        
    def initialize_components(self):
        """Initialize LLM, tools, and memory as per design document"""
        try:
            # Initialize LLM (using environment variables)
            self._setup_llm()
            
            # Initialize tools
            self._setup_tools()
            
            # Initialize memory
            self._setup_memory()
            
            print(" AI Tool Agent initialized successfully")
            return True
            
        except Exception as e:
            print(f" Initialization failed: {e}")
            return False
    
    def _setup_llm(self):
        """Setup LLM component as per FR1.2 and design doc 3.2.1"""
        # In a real implementation, this would initialize OpenAI, Anthropic, etc.
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            # For demo/example usage we allow running without an API key by
            # falling back to a mocked LLM. In production this should be a
            # hard error.
            print("  OPENAI_API_KEY not set. Falling back to mock LLM for demo.")

        # Mock LLM setup - replace with actual Langchain LLM when available
        self.llm = {"type": "ChatOpenAI", "model": "gpt-4", "temperature": 0}
        print("🔧 LLM component initialized")
    
    def _setup_tools(self):
        """Setup tools as per FR2.1 and design doc 3.2.3"""
        # Mock tools - replace with actual Langchain tools
        self.tools = [
            {"name": "search", "description": "Web search tool"},
            {"name": "calculator", "description": "Mathematical calculations"},
            {"name": "database_query", "description": "Database access tool"}
        ]
        print("🔧 Tools initialized")
    
    def _setup_memory(self):
        """Setup memory as per FR3.4 and design doc 3.2.4"""
        self.memory = {
            "short_term": [],  # Conversation history
            "long_term": {}    # Vector database reference
        }
        print("🔧 Memory components initialized")
    
    def process_task(self, user_input: str, pattern: str = "react") -> Dict[str, Any]:
        """
        Main task processing method implementing FR1.1, FR1.2, FR1.3, FR1.4
        """
        print(f"\n Processing task: {user_input}")
        print(f" Using pattern: {pattern.upper()}")
        
        # Update short-term memory
        self.memory["short_term"].append({"role": "user", "content": user_input})
        
        try:
            # Select and execute agentic pattern
            if pattern in self.agent_patterns:
                result = self.agent_patterns[pattern](user_input)
            else:
                result = self.react_pattern(user_input)
            
            # Update memory with result
            self.memory["short_term"].append({"role": "assistant", "content": result["response"]})
            
            return {
                "success": True,
                "response": result["response"],
                "reasoning_steps": result.get("reasoning_steps", []),
                "tools_used": result.get("tools_used", []),
                "pattern_used": pattern
            }
            
        except Exception as e:
            error_msg = f"Error processing task: {e}"
            print(f" {error_msg}")
            return {"success": False, "error": error_msg}
    
    def chain_of_thought(self, user_input: str) -> Dict[str, Any]:
        """Implement Chain-of-Thought pattern (FR3.1)"""
        print(" Using Chain-of-Thought reasoning...")
        
        reasoning_steps = [
            "Step 1: Analyze the user's query to understand the core request",
            "Step 2: Break down the problem into logical sub-tasks",
            "Step 3: Execute each sub-task sequentially",
            "Step 4: Combine results to form final answer"
        ]
        
        # Simulate CoT reasoning
        for step in reasoning_steps:
            print(f"   {step}")
        
        # Generate final response
        response = f"Based on step-by-step analysis: {user_input.upper()} requires systematic approach."
        
        return {
            "response": response,
            "reasoning_steps": reasoning_steps,
            "tools_used": ["reasoning"]
        }
    
    def react_pattern(self, user_input: str) -> Dict[str, Any]:
        """Implement ReAct pattern (FR3.3)"""
        print(" Using ReAct pattern...")
        
        steps = []
        tools_used = []
        current_state = user_input
        
        # Reason-Act loop
        for i in range(3):  # Limit iterations for demo
            # Reason step
            thought = f"Thought {i+1}: Analyzing how to approach this problem"
            steps.append(thought)
            print(f"   {thought}")
            
            # Act step (tool usage)
            if "calculate" in user_input.lower():
                tool = "calculator"
                tools_used.append(tool)
                action = f"Action {i+1}: Using {tool} to perform calculations"
                steps.append(action)
                print(f"   {action}")
            
            elif "search" in user_input.lower() or "find" in user_input.lower():
                tool = "search"
                tools_used.append(tool)
                action = f"Action {i+1}: Using {tool} to find information"
                steps.append(action)
                print(f"   {action}")
            
            else:
                action = f"Action {i+1}: Generating response based on reasoning"
                steps.append(action)
                print(f"   {action}")
                break
        
        response = f"Completed ReAct process for: {user_input}. Used tools: {list(set(tools_used))}"
        
        return {
            "response": response,
            "reasoning_steps": steps,
            "tools_used": list(set(tools_used))
        }
    
    def tree_of_thought(self, user_input: str) -> Dict[str, Any]:
        """Implement Tree-of-Thought pattern (FR3.1)"""
        print(" Using Tree-of-Thought reasoning...")
        
        # Generate multiple reasoning paths
        paths = [
            ["Path A: Analytical approach", "→ Logical decomposition", "→ Mathematical reasoning"],
            ["Path B: Creative approach", "→ Alternative perspectives", "→ Innovative solutions"],
            ["Path C: Practical approach", "→ Real-world constraints", "→ Feasibility analysis"]
        ]
        
        for path in paths:
            print("   " + " | ".join(path))
        
        # Evaluate and select best path (simplified)
        best_path = paths[0]
        response = f"After evaluating multiple paths, selected: {best_path[0]} for: {user_input}"
        
        return {
            "response": response,
            "reasoning_steps": [step for path in paths for step in path],
            "tools_used": ["multi_path_reasoning"]
        }
    
    def self_consistency(self, user_input: str) -> Dict[str, Any]:
        """Implement Self-Consistency pattern (FR3.2)"""
        print(" Using Self-Consistency check...")
        
        # Generate multiple responses
        responses = [
            f"Response A: Primary analysis suggests {user_input} is straightforward.",
            f"Response B: Alternative view considers {user_input} from different angle.",
            f"Response C: Comprehensive analysis of {user_input} covering all aspects."
        ]
        
        # Check consistency and select best
        print("   Generating multiple responses...")
        for i, resp in enumerate(responses):
            print(f"   Option {i+1}: {resp}")
        
        consistent_response = f"Consensus reached: {user_input} requires integrated approach combining all perspectives."
        
        return {
            "response": consistent_response,
            "reasoning_steps": responses,
            "tools_used": ["consistency_check"]
        }


class MCPServer:
    """
    Mock MCP Server implementation as per NFR3.1 and design doc section 5
    """
    
    def __init__(self, agent: AIToolAgent):
        self.agent = agent
        self.registered_tools = []
    
    def register_tools(self):
        """Register tools with MCP server as per design doc 5.1"""
        self.registered_tools = self.agent.tools
        print(f" Registered {len(self.registered_tools)} tools with MCP server")
    
    def handle_request(self, user_input: str, pattern: str = "react") -> Dict[str, Any]:
        """Handle client request through MCP interface"""
        print(f"\n MCP Server received request: {user_input}")
        
        # Process through agent
        result = self.agent.process_task(user_input, pattern)
        
        # Add MCP metadata
        result["mcp_metadata"] = {
            "tools_available": len(self.registered_tools),
            "server_version": "1.0",
            "protocol": "MCP"
        }
        
        return result


def main():
    """
    Main demonstration function showing the complete AI Tool Agent system
    """
    print(" AI Tool Agent System Starting...")
    print("=" * 50)
    
    # Initialize the AI Tool Agent
    agent = AIToolAgent()
    
    if not agent.initialize_components():
        print("Failed to initialize agent. Exiting.")
        return
    
    # Initialize MCP Server
    mcp_server = MCPServer(agent)
    mcp_server.register_tools()
    
    print("\n" + "=" * 50)
    print(" Demonstration Starting...")
    print("=" * 50)
    
    # Test different patterns and scenarios
    test_cases = [
        ("Calculate the square root of 256", "react"),
        ("Search for latest AI developments", "cot"),
        ("Plan a complex multi-step project", "tot"),
        ("Solve this ambiguous problem", "self_consistency")
    ]
    
    for user_input, pattern in test_cases:
        print(f"\n{'='*30}")
        print(f"TEST CASE: {user_input}")
        print(f"{'='*30}")
        
        # Process through MCP server
        result = mcp_server.handle_request(user_input, pattern)
        
        print(f"\n RESULT:")
        print(f"   Success: {result['success']}")
        print(f"   Response: {result['response']}")
        print(f"   Pattern: {result['pattern_used'].upper()}")
        print(f"   Tools Used: {result.get('tools_used', [])}")
        
        if not result['success']:
            print(f"   Error: {result['error']}")
    
    print(f"\n{'='*50}")
    print(" Demonstration Completed!")
    print(" Agent Performance Summary:")
    print(f"   - Tools Available: {len(agent.tools)}")
    print(f"   - Patterns Implemented: {len(agent.agent_patterns)}")
    print(f"   - Memory Entries: {len(agent.memory['short_term'])}")
    print(f"   - MCP Tools Registered: {len(mcp_server.registered_tools)}")


if __name__ == "__main__":
    main()