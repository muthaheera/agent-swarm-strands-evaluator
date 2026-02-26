"""
Custom LLM-as-Judge Evaluator
Simple dimension-based evaluation
"""

from typing import List, Dict, Any, Union
from dataclasses import dataclass
import anthropic
import json
import re


@dataclass
class DimensionScore:
    """Score for a single dimension"""
    dimension: str
    score: float  # 0-1
    reasoning: str
    passed: bool


@dataclass
class CustomEvalResult:
    """Result from custom LLM-as-judge evaluation"""
    dimension_scores: List[DimensionScore]
    overall_score: float
    passed: bool
    

class CustomLLMJudge:
    """
    LLM-as-Judge evaluator with simple dimension list
    
    Usage:
        judge = CustomLLMJudge(
            model="claude-sonnet-4-20250514",
            dimensions=["accuracy", "helpfulness", "clarity"]
        )
        
        result = judge.evaluate(
            prompt="User's question",
            response="Agent's response",
            trace_data={...}
        )
    """
    
    def __init__(
        self,
        model: str = "claude-sonnet-4-20250514",
        dimensions: List[Union[str, Dict[str, float]]] = None,
        api_key: str = None
    ):
        """
        Initialize custom LLM judge
        
        Args:
            model: Model name (claude-sonnet-4, claude-opus-4, etc.)
            dimensions: List of dimension names or {name: weight} dicts
            api_key: Anthropic API key (or use ANTHROPIC_API_KEY env var)
        """
        self.model = model
        self.dimensions = dimensions or ["accuracy", "helpfulness"]
        self.api_key = api_key
        
        # Parse dimensions and weights
        self.dimension_weights = {}
        for dim in self.dimensions:
            if isinstance(dim, str):
                # Equal weight for all
                self.dimension_weights[dim] = 1.0 / len(self.dimensions)
            elif isinstance(dim, dict):
                # Custom weight specified
                for name, weight in dim.items():
                    self.dimension_weights[name] = weight
        
        # Normalize weights to sum to 1.0
        total_weight = sum(self.dimension_weights.values())
        if total_weight > 0:
            self.dimension_weights = {
                k: v / total_weight 
                for k, v in self.dimension_weights.items()
            }
        
        # Initialize Anthropic client
        self.client = anthropic.Anthropic(api_key=api_key)
        
        print(f"✓ Custom LLM Judge initialized")
        print(f"  Model: {model}")
        print(f"  Dimensions: {list(self.dimension_weights.keys())}")
    
    def evaluate(
        self,
        prompt: str,
        response: str,
        trace_data: Dict[str, Any] = None,
        expected: Dict[str, Any] = None
    ) -> CustomEvalResult:
        """
        Evaluate response across all dimensions
        
        Args:
            prompt: User's original query
            response: Agent's response
            trace_data: OpenTelemetry trace data (optional)
            expected: Expected behavior (agents, tools, etc.)
        
        Returns:
            CustomEvalResult with scores for each dimension
        """
        dimension_scores = []
        
        # Evaluate each dimension
        for dimension, weight in self.dimension_weights.items():
            score_result = self._evaluate_dimension(
                dimension,
                prompt,
                response,
                trace_data,
                expected
            )
            dimension_scores.append(score_result)
        
        # Calculate weighted overall score
        overall_score = sum(
            score.score * self.dimension_weights[score.dimension]
            for score in dimension_scores
        )
        
        # Determine pass/fail
        passed = all(score.passed for score in dimension_scores)
        
        return CustomEvalResult(
            dimension_scores=dimension_scores,
            overall_score=overall_score,
            passed=passed
        )
    
    def _evaluate_dimension(
        self,
        dimension: str,
        prompt: str,
        response: str,
        trace_data: Dict[str, Any],
        expected: Dict[str, Any]
    ) -> DimensionScore:
        """Evaluate a single dimension using LLM-as-judge"""
        
        # Build evaluation prompt
        eval_prompt = self._build_prompt(
            dimension,
            prompt,
            response,
            trace_data,
            expected
        )
        
        # Call Claude
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                temperature=0.0,
                messages=[{"role": "user", "content": eval_prompt}]
            )
            
            judge_response = message.content[0].text
            
            # Parse response
            parsed = self._parse_judge_response(judge_response)
            
            return DimensionScore(
                dimension=dimension,
                score=parsed['score'],
                reasoning=parsed['reasoning'],
                passed=parsed['score'] >= 0.7  # Default threshold
            )
        
        except Exception as e:
            print(f"  ✗ Error evaluating {dimension}: {str(e)}")
            return DimensionScore(
                dimension=dimension,
                score=0.0,
                reasoning=f"Evaluation failed: {str(e)}",
                passed=False
            )
    
    def _build_prompt(
        self,
        dimension: str,
        prompt: str,
        response: str,
        trace_data: Dict,
        expected: Dict
    ) -> str:
        """Build evaluation prompt for LLM judge"""
        
        eval_prompt = f"""You are evaluating an AI agent's response.

**User Query:**
{prompt}

**Agent Response:**
{response}
"""
        
        # Add trace data if available
        if trace_data:
            eval_prompt += f"""
**Execution Traces:**
- Agents involved: {', '.join(trace_data.get('agents', []))}
- Tools called: {', '.join(trace_data.get('tools', []))}
- Total cost: ${trace_data.get('cost', 0):.4f}
- Latency: {trace_data.get('latency_ms', 0):.0f}ms
"""
        
        # Add expected behavior if available
        if expected:
            eval_prompt += f"""
**Expected Behavior:**
- Expected agents: {', '.join(expected.get('agents', []))}
- Expected tools: {', '.join(expected.get('tools', []))}
- Should contain: {', '.join(expected.get('contains', []))}
"""
        
        # Add dimension-specific instructions
        eval_prompt += f"""
**Evaluate for "{dimension}":**

Rate the response on "{dimension}" from 0.0 to 1.0.

Consider:
- What does "{dimension}" mean in this context?
- How well does the response demonstrate this quality?
- What could be improved?

**Output Format (JSON only, no markdown):**
{{
  "score": 0.0-1.0,
  "reasoning": "Explain your score in 2-3 sentences."
}}
"""
        
        return eval_prompt
    
    def _parse_judge_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM judge's response"""
        
        try:
            # Try to extract JSON
            json_match = re.search(r'\{[^}]+\}', response, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group())
                return {
                    'score': float(parsed.get('score', 0.0)),
                    'reasoning': parsed.get('reasoning', 'No reasoning provided')
                }
        except:
            pass
        
        # Fallback: try to extract score from text
        score_match = re.search(r'score["\s:]+([0-9.]+)', response, re.IGNORECASE)
        if score_match:
            return {
                'score': float(score_match.group(1)),
                'reasoning': response
            }
        
        # Failed to parse
        return {
            'score': 0.0,
            'reasoning': f"Failed to parse: {response}"
        }


if __name__ == "__main__":
    # Test the custom judge
    import os
    
    # Only run if API key available
    if os.getenv('ANTHROPIC_API_KEY'):
        judge = CustomLLMJudge(
            dimensions=["accuracy", "helpfulness", "clarity"]
        )
        
        result = judge.evaluate(
            prompt="Where is the ISS right now?",
            response="The ISS is currently at latitude 23.45°, longitude -102.31°, altitude 408km, traveling at 27,600 km/h.",
            trace_data={
                'agents': ['coordinator', 'iss_tracker'],
                'tools': ['get_iss_location'],
                'cost': 0.015,
                'latency_ms': 1240
            },
            expected={
                'agents': ['coordinator', 'iss_tracker'],
                'tools': ['get_iss_location'],
                'contains': ['latitude', 'longitude']
            }
        )
        
        print(f"\n✓ Evaluation complete!")
        print(f"Overall score: {result.overall_score:.2f}")
        print(f"Passed: {result.passed}")
        print(f"\nDimension scores:")
        for score in result.dimension_scores:
            print(f"  {score.dimension}: {score.score:.2f}")
            print(f"    {score.reasoning}")
    else:
        print("Skipping test (no ANTHROPIC_API_KEY)")
