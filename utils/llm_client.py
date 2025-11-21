"""
LLM Client Wrapper
Author: [Your Name]
Student ID: [Your Student ID]

This module provides a unified interface for interacting with different LLM providers.
"""

import os
from typing import Optional, Dict, Any
from config import (
    LLM_PROVIDER, OPENAI_API_KEY, ANTHROPIC_API_KEY,
    OPENAI_MODEL, ANTHROPIC_MODEL, TEMPERATURE
)
from tracking.usage_tracker import UsageTracker


class LLMClient:
    """
    Unified LLM client that supports multiple providers
    """
    
    def __init__(self, usage_tracker: Optional[UsageTracker] = None, agent_id: str = "unknown"):
        """
        Initialize LLM client
        
        Args:
            usage_tracker: Optional usage tracker instance
            agent_id: ID of the agent using this client
        """
        self.provider = LLM_PROVIDER
        self.usage_tracker = usage_tracker
        self.agent_id = agent_id
        self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the LLM provider based on configuration"""
        import sys
        import traceback
        
        if self.provider == "openai":
            print(f"[LLMClient] Initializing OpenAI provider for agent: {self.agent_id}")
            print(f"[LLMClient] Python path: {sys.executable}")
            print(f"[LLMClient] Provider: {self.provider}")
            
            try:
                print("[LLMClient] Attempting to import OpenAI...")
                from openai import OpenAI
                print("[LLMClient] [OK] OpenAI imported successfully")
                print(f"[LLMClient] OpenAI module location: {OpenAI.__module__}")
                
                if not OPENAI_API_KEY:
                    raise ValueError("OPENAI_API_KEY not set in environment")
                
                print("[LLMClient] Creating OpenAI client...")
                self.client = OpenAI(api_key=OPENAI_API_KEY)
                self.model = OPENAI_MODEL
                print(f"[LLMClient] [OK] OpenAI client created with model: {self.model}")
                
            except ImportError as e:
                print(f"[LLMClient] [ERROR] ImportError: {str(e)}")
                print("[LLMClient] Full traceback:")
                traceback.print_exc()
                print(f"[LLMClient] Python path: {sys.path}")
                raise ImportError(f"openai package not installed. Run: pip install openai. Error: {str(e)}")
            except Exception as e:
                print(f"[LLMClient] [ERROR] Exception: {str(e)}")
                print("[LLMClient] Full traceback:")
                traceback.print_exc()
                raise Exception(f"Failed to initialize OpenAI client: {str(e)}")
        
        elif self.provider == "anthropic":
            try:
                from anthropic import Anthropic
                if not ANTHROPIC_API_KEY:
                    raise ValueError("ANTHROPIC_API_KEY not set in environment")
                self.client = Anthropic(api_key=ANTHROPIC_API_KEY)
                self.model = ANTHROPIC_MODEL
            except ImportError:
                raise ImportError("anthropic package not installed. Run: pip install anthropic")
        
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 2000,
        temperature: float = None
    ) -> str:
        """
        Generate text using the LLM
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (uses config default if None)
            
        Returns:
            Generated text
        """
        if temperature is None:
            temperature = TEMPERATURE
        
        try:
            if self.provider == "openai":
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=temperature
                )
                
                content = response.choices[0].message.content
                usage = response.usage
                
                # Calculate cost based on OpenAI pricing (as of 2024)
                # Pricing for gpt-4-turbo-preview: $0.01 per 1K input tokens, $0.03 per 1K output tokens
                # Pricing for gpt-4: $0.03 per 1K input tokens, $0.06 per 1K output tokens
                # Pricing for gpt-3.5-turbo: $0.0005 per 1K input tokens, $0.0015 per 1K output tokens
                cost = None
                if "gpt-4-turbo" in self.model.lower() or "gpt-4-1106" in self.model.lower():
                    cost = (usage.prompt_tokens / 1000 * 0.01) + (usage.completion_tokens / 1000 * 0.03)
                elif "gpt-4" in self.model.lower():
                    cost = (usage.prompt_tokens / 1000 * 0.03) + (usage.completion_tokens / 1000 * 0.06)
                elif "gpt-3.5" in self.model.lower():
                    cost = (usage.prompt_tokens / 1000 * 0.0005) + (usage.completion_tokens / 1000 * 0.0015)
                
                # Track usage
                if self.usage_tracker:
                    self.usage_tracker.record_usage(
                        agent_id=self.agent_id,
                        provider="openai",
                        model=self.model,
                        prompt_tokens=usage.prompt_tokens,
                        completion_tokens=usage.completion_tokens,
                        cost=cost
                    )
                
                return content
            
            elif self.provider == "anthropic":
                messages = []
                if system_prompt:
                    messages.append({"role": "user", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})
                
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    messages=messages
                )
                
                content = response.content[0].text
                usage = response.usage
                
                # Track usage
                if self.usage_tracker:
                    self.usage_tracker.record_usage(
                        agent_id=self.agent_id,
                        provider="anthropic",
                        model=self.model,
                        prompt_tokens=usage.input_tokens,
                        completion_tokens=usage.output_tokens
                    )
                
                return content
        
        except Exception as e:
            raise Exception(f"LLM generation failed: {str(e)}")
    
    def generate_sync(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 2000,
        temperature: float = None
    ) -> str:
        """
        Synchronous version of generate (for non-async contexts)
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            
        Returns:
            Generated text
        """
        import asyncio
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(
            self.generate(prompt, system_prompt, max_tokens, temperature)
        )

