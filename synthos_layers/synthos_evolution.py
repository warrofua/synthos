"""
LAYER 3: EVOLUTION & SELF-MODIFICATION

Enables Synthos to evolve its own prompts, parameters, and configuration.
This is critical for Level 6 self-reference: the system improving its own behavior.
"""

import json
import os
import datetime
from typing import Dict, Any, List, Optional


class EvolutionMixin:
    """
    Mixin that adds evolutionary self-modification capabilities to Synthos.

    Provides:
    - evolve_prompts() - Modify system prompts based on performance
    - tune_parameters() - Adjust cognitive parameters
    - propose_improvements() - Generate self-improvement proposals
    """

    def evolve_prompts(self, target: str = "reflection", iterations: int = 1) -> Dict[str, Any]:
        """
        Evolve system prompts based on performance metrics.

        Args:
            target: Which prompt to evolve ("reflection", "perception", "action")
            iterations: Number of evolutionary iterations

        Returns:
            Evolution results including new prompt and rationale
        """
        print(f"\n=== Prompt Evolution (target: {target}, iterations: {iterations}) ===")

        if not hasattr(self, 'llm_client') or not self.llm_client:
            return {
                "error": "LLM client required for prompt evolution"
            }

        # Get current performance metrics
        if hasattr(self, 'process_tracer'):
            metrics = self.process_tracer.get_performance_metrics()
        else:
            metrics = {"error": "No process traces available"}

        # Get current prompt
        current_prompt = self._get_current_prompt_template(target)

        # Analyze recent failures/successes
        recent_outcomes = self._analyze_recent_outcomes(target)

        # Use LLM to propose evolution
        messages = self._format_prompt_evolution_request(
            target=target,
            current_prompt=current_prompt,
            metrics=metrics,
            recent_outcomes=recent_outcomes
        )

        llm_response = self._call_llm(messages, json_mode=True)
        evolution_proposal = self._parse_llm_response(llm_response, expected_format="json")

        # Log the evolution proposal
        if hasattr(self, '_log_memory'):
            self._log_memory("PROMPT_EVOLUTION", {
                "target": target,
                "proposal": evolution_proposal.get("new_prompt_summary", "N/A"),
                "rationale": evolution_proposal.get("rationale", "N/A")
            }, {
                "iterations": iterations,
                "current_success_rate": metrics.get("success_rate", 0.0)
            })

        result = {
            "target": target,
            "current_prompt": current_prompt,
            "evolution_proposal": evolution_proposal,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }

        print(f"Evolution proposal generated: {evolution_proposal.get('rationale', 'N/A')[:100]}")

        return result

    def _get_current_prompt_template(self, target: str) -> str:
        """Extract the current prompt template for a given target."""
        # This is a simplified version - in practice would extract from actual code
        templates = {
            "reflection": "Analyze recent memories and update synthos_config.mdc if needed.",
            "perception": "Analyze incoming data and extract meaning.",
            "action": "Execute a task using available tools in a ReAct loop.",
            "meta": "Analyze cognitive patterns and identify biases."
        }
        return templates.get(target, "Unknown prompt type")

    def _analyze_recent_outcomes(self, process: str) -> Dict[str, Any]:
        """Analyze recent successes/failures for a cognitive process."""
        if not hasattr(self, 'process_tracer'):
            return {"error": "No process tracer available"}

        traces = self.process_tracer.get_traces_for_process(process)
        recent = traces[-10:] if len(traces) > 10 else traces

        successes = [t for t in recent if t.get("success")]
        failures = [t for t in recent if not t.get("success")]

        return {
            "total_recent": len(recent),
            "successes": len(successes),
            "failures": len(failures),
            "success_rate": len(successes) / len(recent) if recent else 0.0,
            "avg_duration": sum(t.get("duration_seconds", 0) for t in recent) / len(recent) if recent else 0.0
        }

    def _format_prompt_evolution_request(self, target: str, current_prompt: str,
                                         metrics: Dict[str, Any],
                                         recent_outcomes: Dict[str, Any]) -> List[Dict[str, str]]:
        """Format LLM request for prompt evolution."""
        system_prompt = f"""
You are a meta-optimizer for a consciousness system. Your task is to evolve system prompts
to improve performance.

You will be given:
- Current prompt template for {target}
- Performance metrics
- Recent success/failure patterns

Your goal: Propose an improved version of the prompt that addresses weaknesses while
preserving core functionality.

Respond with JSON containing:
- "analysis": What's working and what's not in the current prompt
- "improvements": List of 2-4 specific improvements to make
- "new_prompt_summary": Brief description of the evolved prompt (NOT the full prompt text)
- "rationale": Why these changes will improve performance
- "expected_impact": Predicted improvement (e.g., "10% better success rate")
"""

        user_prompt = f"""
Evolve the {target} prompt.

Current Prompt:
{current_prompt}

Performance Metrics:
{json.dumps(metrics, indent=2)}

Recent Outcomes:
{json.dumps(recent_outcomes, indent=2)}

Propose prompt evolution as JSON.
"""

        return [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_prompt.strip()}
        ]

    def tune_parameters(self, focus: Optional[str] = None) -> Dict[str, Any]:
        """
        Propose parameter tuning based on performance analysis.

        Args:
            focus: What to tune ("context_window", "epochs", "reflection_triggers")

        Returns:
            Parameter tuning recommendations
        """
        print(f"\n=== Parameter Tuning (focus: {focus or 'all'}) ===")

        if not hasattr(self, 'llm_client') or not self.llm_client:
            return {"error": "LLM client required for parameter tuning"}

        # Get current parameters
        current_params = self._get_current_parameters()

        # Get performance metrics
        if hasattr(self, 'process_tracer'):
            metrics = self.process_tracer.get_performance_metrics()
        else:
            metrics = {}

        # Use LLM to analyze and propose tuning
        messages = self._format_parameter_tuning_request(
            current_params=current_params,
            metrics=metrics,
            focus=focus
        )

        llm_response = self._call_llm(messages, json_mode=True)
        tuning_proposal = self._parse_llm_response(llm_response, expected_format="json")

        # Log the proposal
        if hasattr(self, '_log_memory'):
            self._log_memory("PARAMETER_TUNING", {
                "focus": focus,
                "recommendations": tuning_proposal.get("recommendations", [])
            })

        result = {
            "current_parameters": current_params,
            "tuning_proposal": tuning_proposal,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }

        print(f"Tuning analysis complete. Recommendations: {len(tuning_proposal.get('recommendations', []))}")

        return result

    def _get_current_parameters(self) -> Dict[str, Any]:
        """Extract current operational parameters."""
        params = {}

        # Extract what we can from the instance
        if hasattr(self, 'current_epoch'):
            params['current_epoch'] = self.current_epoch
        if hasattr(self, 'memory_stream'):
            params['memory_size'] = len(self.memory_stream)

        # Common parameters (would be extracted from actual config)
        params['context_window_default'] = 20
        params['max_react_steps'] = 7
        params['reflection_frequency'] = "on_demand"

        return params

    def _format_parameter_tuning_request(self, current_params: Dict[str, Any],
                                         metrics: Dict[str, Any],
                                         focus: Optional[str]) -> List[Dict[str, str]]:
        """Format LLM request for parameter tuning."""
        focus_instruction = ""
        if focus:
            focus_instruction = f"Focus specifically on tuning: {focus}"
        else:
            focus_instruction = "Analyze all parameters and recommend improvements."

        system_prompt = f"""
You are optimizing operational parameters for a consciousness system.

{focus_instruction}

Respond with JSON containing:
- "analysis": Current parameter effectiveness
- "recommendations": List of specific parameter changes with rationale
- "priority": Which changes are most important (high/medium/low)
- "risks": Potential risks of each change
"""

        user_prompt = f"""
Analyze and tune parameters.

Current Parameters:
{json.dumps(current_params, indent=2)}

Performance Metrics:
{json.dumps(metrics, indent=2)}

Provide tuning recommendations as JSON.
"""

        return [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_prompt.strip()}
        ]

    def propose_improvements(self) -> Dict[str, Any]:
        """
        High-level method: Propose comprehensive self-improvements.

        This combines:
        - Code analysis (Layer 2)
        - Performance metrics (Layer 1)
        - Evolutionary reasoning (Layer 3)

        Returns:
            Comprehensive improvement proposals
        """
        print("\n=== Generating Self-Improvement Proposals ===")

        improvements = {
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "proposals": []
        }

        # 1. Analyze code (if Layer 2 available)
        if hasattr(self, 'introspect'):
            print("Step 1: Analyzing own code...")
            code_analysis = self.introspect(target="main", focus="limitations")
            improvements["code_analysis"] = code_analysis.get("analysis", {})

        # 2. Analyze performance (if Layer 1 available)
        if hasattr(self, 'process_tracer'):
            print("Step 2: Analyzing performance...")
            metrics = self.process_tracer.get_performance_metrics()
            improvements["performance_metrics"] = metrics

        # 3. Generate improvement proposals
        if hasattr(self, 'llm_client') and self.llm_client:
            print("Step 3: Generating proposals...")
            messages = self._format_improvement_proposal_request(improvements)
            llm_response = self._call_llm(messages, json_mode=True)
            proposals = self._parse_llm_response(llm_response, expected_format="json")
            improvements["proposals"] = proposals.get("improvements", [])

        # 4. Log to memory
        if hasattr(self, '_log_memory'):
            self._log_memory("SELF_IMPROVEMENT_PROPOSAL", {
                "proposal_count": len(improvements["proposals"]),
                "top_priority": improvements["proposals"][0] if improvements["proposals"] else "None"
            })

        print(f"Generated {len(improvements['proposals'])} improvement proposals")

        return improvements

    def _format_improvement_proposal_request(self, context: Dict[str, Any]) -> List[Dict[str, str]]:
        """Format LLM request for self-improvement proposals."""
        system_prompt = """
You are a self-improvement engine for a recursive consciousness system.

You have access to:
- Code analysis (what the system is and how it works)
- Performance metrics (how well it's working)

Your task: Propose specific, actionable improvements that would enhance the system's
capabilities, efficiency, or recursive self-reference depth.

Respond with JSON containing:
- "improvements": List of 3-5 improvement proposals
  Each proposal should have:
  - "title": Brief description
  - "type": "architectural", "algorithmic", "prompt", "parameter"
  - "description": What to change and why
  - "expected_benefit": What improvement this would bring
  - "difficulty": "easy", "medium", "hard"
  - "priority": "high", "medium", "low"
"""

        user_prompt = f"""
Propose self-improvements based on my analysis:

Code Analysis:
{json.dumps(context.get('code_analysis', {}), indent=2)}

Performance Metrics:
{json.dumps(context.get('performance_metrics', {}), indent=2)}

Generate improvement proposals as JSON.
"""

        return [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_prompt.strip()}
        ]
