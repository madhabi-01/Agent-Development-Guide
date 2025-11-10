# example_usage.py
"""
Example usage of the AI Tool Agent system
"""

from main import AIToolAgent, MCPServer

def demonstrate_agent_capabilities():
    """Demonstrate all agent capabilities from the requirements document"""
    
    print(" AI Tool Agent Capabilities Demonstration")
    print("Based on Requirement Document and Design Document")
    
    # Initialize system
    agent = AIToolAgent()
    agent.initialize_components()
    
    mcp_server = MCPServer(agent)
    mcp_server.register_tools()
    
    # Test Functional Requirements
    test_scenarios = [
        {
            "name": "Task Understanding (FR1.1)",
            "input": "Help me understand quantum computing basics",
            "pattern": "cot"
        },
        {
            "name": "Tool Utilization (FR1.3)", 
            "input": "Search for Python programming tutorials and calculate 15 * 25",
            "pattern": "react"
        },
        {
            "name": "Complex Reasoning (FR1.2)",
            "input": "Plan a software development project with multiple phases",
            "pattern": "tot"
        },
        {
            "name": "Self-Consistency (FR3.2)",
            "input": "What's the best approach to learn machine learning?",
            "pattern": "self_consistency"
        }
    ]
    
    for scenario in test_scenarios:
        print(f"\n{'='*50}")
        print(f"Testing: {scenario['name']}")
        print(f"{'='*50}")
        
        result = mcp_server.handle_request(
            scenario["input"], 
            scenario["pattern"]
        )
        
        print(f"✓ Input: {scenario['input']}")
        print(f"✓ Pattern: {scenario['pattern']}")
        print(f"✓ Success: {result['success']}")
        print(f"✓ Tools Used: {result.get('tools_used', [])}")

if __name__ == "__main__":
    demonstrate_agent_capabilities()