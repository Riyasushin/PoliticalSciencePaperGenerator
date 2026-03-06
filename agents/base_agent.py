"""Base Agent class with common functionality."""

from abc import ABC
from typing import Any, Dict, List, Optional
import openai
from rich.console import Console
from rich.panel import Panel

console = Console()


class BaseAgent(ABC):
    """Base class for all agents."""
    
    def __init__(
        self,
        name: str,
        model: str = "gpt-4",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        temperature: float = 0.7,
    ):
        self.name = name
        self.model = model
        self.temperature = temperature
        
        # Initialize OpenAI client
        client_kwargs = {}
        if api_key:
            client_kwargs["api_key"] = api_key
        if base_url:
            client_kwargs["base_url"] = base_url
        
        self.client = openai.OpenAI(**client_kwargs)
    
    def log(self, message: str, style: str = "blue"):
        """Log a message with the agent's name."""
        console.print(Panel(message, title=f"[{style}]{self.name}[/{style}]", border_style=style))
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """Make a chat completion request."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content
        except Exception as e:
            self.log(f"Error in API call: {e}", style="red")
            raise
    
    def run(self, *args, **kwargs) -> Any:
        """Run the agent's main logic. Subclasses should override this."""
        raise NotImplementedError(f"{self.name} does not implement run() method")
