"""
Agent for Execution - The Purpose of the entire Pipeline

The Base and the Controller of the Execution is in 'agent'

Gemini and Grok provide custom adapters for their APIs

'launch' is the collector for a general pipeline interface

"""

__all__: list[str] = [
    "Agent",
    "GrokAgent",
    "GeminiAgent",
    "launch",
]
from ._agent import Agent
from ._gemini import GeminiAgent
from ._grok import GrokAgent
