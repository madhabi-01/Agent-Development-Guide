# config.py
"""
Configuration management for AI Tool Agent
"""

import os
from typing import Dict, Any

class Config:
    """Configuration class for AI Tool Agent"""
    
    # LLM Settings
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4")
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2000"))
    
    # Tool Settings
    ENABLED_TOOLS = os.getenv("ENABLED_TOOLS", "search,calculator,database").split(",")
    
    # Memory Settings
    SHORT_TERM_MEMORY_SIZE = int(os.getenv("SHORT_TERM_MEMORY_SIZE", "10"))
    LONG_TERM_MEMORY_ENABLED = os.getenv("LONG_TERM_MEMORY_ENABLED", "true").lower() == "true"
    
    # MCP Server Settings
    MCP_HOST = os.getenv("MCP_HOST", "0.0.0.0")
    MCP_PORT = int(os.getenv("MCP_PORT", "8000"))
    
    # Performance Settings
    MAX_RESPONSE_TIME = int(os.getenv("MAX_RESPONSE_TIME", "30"))  # seconds
    MAX_CONCURRENT_REQUESTS = int(os.getenv("MAX_CONCURRENT_REQUESTS", "10"))
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate configuration as per NFR1.1, NFR1.2"""
        required_env_vars = ["OPENAI_API_KEY"]
        
        for var in required_env_vars:
            if not os.getenv(var):
                print(f" Missing required environment variable: {var}")
                return False
        
        print(" Configuration validated successfully")
        return True
    
    @classmethod
    def get_config_summary(cls) -> Dict[str, Any]:
        """Get configuration summary for logging"""
        return {
            "llm_model": cls.LLM_MODEL,
            "enabled_tools": cls.ENABLED_TOOLS,
            "mcp_server": f"{cls.MCP_HOST}:{cls.MCP_PORT}",
            "performance": {
                "max_response_time": cls.MAX_RESPONSE_TIME,
                "max_concurrent_requests": cls.MAX_CONCURRENT_REQUESTS
            }
        }