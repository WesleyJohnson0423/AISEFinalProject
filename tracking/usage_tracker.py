"""
LLM Usage Tracker
Author: [Your Name]
Student ID: [Your Student ID]

This module tracks and reports LLM usage including API calls and token usage.
"""

from typing import Dict, List, Optional
from datetime import datetime
from dataclasses import dataclass, field
from collections import defaultdict
import json


@dataclass
class LLMUsage:
    """Record of a single LLM API call"""
    timestamp: datetime
    agent_id: str
    provider: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost: Optional[float] = None  # Estimated cost if available


class UsageTracker:
    """
    Tracks LLM usage across all agents in the system
    """
    
    def __init__(self):
        self.usage_records: List[LLMUsage] = []
        self.agent_stats: Dict[str, Dict[str, int]] = defaultdict(lambda: {
            "api_calls": 0,
            "total_tokens": 0,
            "prompt_tokens": 0,
            "completion_tokens": 0
        })
        self.provider_stats: Dict[str, Dict[str, int]] = defaultdict(lambda: {
            "api_calls": 0,
            "total_tokens": 0
        })
    
    def record_usage(
        self,
        agent_id: str,
        provider: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        cost: Optional[float] = None
    ):
        """
        Record an LLM API call
        
        Args:
            agent_id: ID of the agent making the call
            provider: LLM provider (e.g., "openai", "anthropic")
            model: Model name used
            prompt_tokens: Number of tokens in the prompt
            completion_tokens: Number of tokens in the completion
            cost: Estimated cost of the call
        """
        total_tokens = prompt_tokens + completion_tokens
        
        usage = LLMUsage(
            timestamp=datetime.now(),
            agent_id=agent_id,
            provider=provider,
            model=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            cost=cost
        )
        
        self.usage_records.append(usage)
        
        # Update agent statistics
        self.agent_stats[agent_id]["api_calls"] += 1
        self.agent_stats[agent_id]["total_tokens"] += total_tokens
        self.agent_stats[agent_id]["prompt_tokens"] += prompt_tokens
        self.agent_stats[agent_id]["completion_tokens"] += completion_tokens
        
        # Update provider statistics
        self.provider_stats[provider]["api_calls"] += 1
        self.provider_stats[provider]["total_tokens"] += total_tokens
    
    def get_total_stats(self) -> Dict[str, any]:
        """
        Get overall statistics
        
        Returns:
            Dictionary with total API calls and token usage
        """
        total_api_calls = len(self.usage_records)
        total_tokens = sum(record.total_tokens for record in self.usage_records)
        total_prompt_tokens = sum(record.prompt_tokens for record in self.usage_records)
        total_completion_tokens = sum(record.completion_tokens for record in self.usage_records)
        total_cost = sum(record.cost for record in self.usage_records if record.cost)
        
        return {
            "total_api_calls": total_api_calls,
            "total_tokens": total_tokens,
            "total_prompt_tokens": total_prompt_tokens,
            "total_completion_tokens": total_completion_tokens,
            "total_cost": total_cost if total_cost else None,
            "agent_stats": dict(self.agent_stats),
            "provider_stats": dict(self.provider_stats)
        }
    
    def get_agent_stats(self, agent_id: str) -> Dict[str, int]:
        """
        Get statistics for a specific agent
        
        Args:
            agent_id: ID of the agent
            
        Returns:
            Dictionary with agent statistics
        """
        return self.agent_stats.get(agent_id, {
            "api_calls": 0,
            "total_tokens": 0,
            "prompt_tokens": 0,
            "completion_tokens": 0
        })
    
    def get_provider_stats(self, provider: str) -> Dict[str, int]:
        """
        Get statistics for a specific provider
        
        Args:
            provider: LLM provider name
            
        Returns:
            Dictionary with provider statistics
        """
        return self.provider_stats.get(provider, {
            "api_calls": 0,
            "total_tokens": 0
        })
    
    def export_report(self, filepath: str):
        """
        Export usage report to JSON file
        
        Args:
            filepath: Path to save the report
        """
        report = {
            "summary": self.get_total_stats(),
            "detailed_records": [
                {
                    "timestamp": record.timestamp.isoformat(),
                    "agent_id": record.agent_id,
                    "provider": record.provider,
                    "model": record.model,
                    "prompt_tokens": record.prompt_tokens,
                    "completion_tokens": record.completion_tokens,
                    "total_tokens": record.total_tokens,
                    "cost": record.cost
                }
                for record in self.usage_records
            ]
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
    
    def reset(self):
        """Reset all tracking data"""
        self.usage_records.clear()
        self.agent_stats.clear()
        self.provider_stats.clear()

