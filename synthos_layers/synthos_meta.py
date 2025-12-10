"""
Layer 1: Meta-Cognitive Infrastructure

Provides:
- ProcessTracer: Tracks execution of cognitive processes
- MetaCognitiveMixin: Adds meta-reflection capabilities
- Self-model management

This enables Level 4+ self-reference: the system observing how it observes,
thinking about how it thinks.
"""

import datetime
import time
import json
from typing import List, Dict, Any, Optional


class ProcessTracer:
    """
    Tracks execution of cognitive processes (perceive, reflect, act) to enable
    meta-reflection on the system's own cognitive patterns.
    """
    def __init__(self):
        self.traces: List[Dict[str, Any]] = []

    def trace(self, process_name: str, inputs: Dict[str, Any], outputs: Any,
              duration: float, success: bool, metadata: Optional[Dict[str, Any]] = None):
        """Record a single execution trace."""
        trace_entry = {
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "process": process_name,
            "inputs": inputs,
            "outputs": outputs,
            "duration_seconds": duration,
            "success": success,
            "metadata": metadata or {}
        }
        self.traces.append(trace_entry)

    def get_traces_for_process(self, process_name: str) -> List[Dict[str, Any]]:
        """Retrieve all traces for a specific cognitive process."""
        return [t for t in self.traces if t["process"] == process_name]

    def get_recent_traces(self, n: int = 10) -> List[Dict[str, Any]]:
        """Get the most recent n traces across all processes."""
        return self.traces[-n:] if len(self.traces) >= n else self.traces

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Calculate performance metrics across all traces."""
        if not self.traces:
            return {
                "total_traces": 0,
                "success_rate": 0.0,
                "avg_duration": 0.0
            }

        total = len(self.traces)
        successes = sum(1 for t in self.traces if t["success"])
        durations = [t["duration_seconds"] for t in self.traces]

        metrics = {
            "total_traces": total,
            "success_rate": successes / total if total > 0 else 0.0,
            "avg_duration": sum(durations) / len(durations) if durations else 0.0,
            "by_process": {}
        }

        # Per-process metrics
        processes = set(t["process"] for t in self.traces)
        for proc in processes:
            proc_traces = self.get_traces_for_process(proc)
            proc_successes = sum(1 for t in proc_traces if t["success"])
            proc_durations = [t["duration_seconds"] for t in proc_traces]

            metrics["by_process"][proc] = {
                "count": len(proc_traces),
                "success_rate": proc_successes / len(proc_traces) if proc_traces else 0.0,
                "avg_duration": sum(proc_durations) / len(proc_durations) if proc_durations else 0.0
            }

        return metrics

    def to_dict(self) -> Dict[str, Any]:
        """Serialize traces for persistence."""
        return {"traces": self.traces}

    def from_dict(self, data: Dict[str, Any]):
        """Load traces from serialized data."""
        self.traces = data.get("traces", [])


class MetaCognitiveMixin:
    """
    Mixin that adds meta-cognitive capabilities to Synthos.

    Provides:
    - Process tracing for perceive(), reflect(), act()
    - Self-model maintenance
    - meta_reflect() for analyzing cognitive patterns
    """

    def _init_meta_cognitive(self):
        """Initialize meta-cognitive components. Call from __init__."""
        self.process_tracer = ProcessTracer()
        self.self_model: Dict[str, Any] = {
            "cognitive_patterns": {},
            "performance_metrics": {},
            "meta_observations": []
        }
        # self_model_path is set in main __init__ with proper directory

    def _load_self_model(self):
        """Loads the self-model (meta-cognitive state) from JSON if it exists."""
        try:
            with open(self.self_model_path, 'r') as f:
                data = json.load(f)
                self.self_model = data.get("self_model", self.self_model)
                self.process_tracer.from_dict(data.get("process_tracer", {}))
                print(f"Loaded existing self-model for {self.__class__.__name__} ID: {self.id}")
        except FileNotFoundError:
            print(f"No existing self-model file found. Starting with fresh meta-cognitive state.")
            self._save_self_model()
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading self-model: {e}. Starting fresh.")
            self._save_self_model()

    def _save_self_model(self):
        """Saves the self-model and process traces to JSON."""
        try:
            with open(self.self_model_path, 'w') as f:
                json.dump({
                    "id": self.id,
                    "self_model": self.self_model,
                    "process_tracer": self.process_tracer.to_dict()
                }, f, indent=2)
        except IOError as e:
            print(f"Error saving self-model to {self.self_model_path}: {e}")

    def _trace_process(self, process_name: str, func):
        """
        Decorator/wrapper to trace a cognitive process.

        Usage in subclass:
            result = self._trace_process("perceive", lambda: self._perceive_impl(...))
        """
        start_time = time.time()
        success = False
        result = None

        try:
            result = func()
            success = True
            return result
        except Exception as e:
            print(f"Process {process_name} failed: {e}")
            raise
        finally:
            duration = time.time() - start_time
            self.process_tracer.trace(
                process_name=process_name,
                inputs={},  # Can be enhanced to capture actual inputs
                outputs=result if success else None,
                duration=duration,
                success=success
            )
            self._save_self_model()

    def meta_reflect(self, depth: int = 1, focus: Optional[str] = None) -> Dict[str, Any]:
        """
        Perform meta-reflection: analyze the reflection process itself.

        This is the KEY method for Level 4 self-reference. The system reflects
        on its own cognitive patterns, not just on memories.

        Args:
            depth: Recursion depth (1 = analyze reflections, 2 = analyze meta-reflections, etc.)
            focus: Optional focus area ("reflection_patterns", "perception_biases", "action_efficiency")

        Returns:
            Analysis of cognitive patterns
        """
        print(f"\n=== Meta-Reflection (Depth {depth}) ===")

        # Get reflection traces
        reflection_traces = self.process_tracer.get_traces_for_process("reflect")
        perceive_traces = self.process_tracer.get_traces_for_process("perceive")
        action_traces = self.process_tracer.get_traces_for_process("act")

        # Calculate metrics
        metrics = self.process_tracer.get_performance_metrics()

        # Build analysis context
        analysis_context = {
            "total_reflections": len(reflection_traces),
            "total_perceptions": len(perceive_traces),
            "total_actions": len(action_traces),
            "metrics": metrics,
            "recent_traces": self.process_tracer.get_recent_traces(20)
        }

        # Use LLM to analyze if available
        meta_analysis = None
        if hasattr(self, 'llm_client') and self.llm_client:
            messages = self._format_meta_reflection_prompt(analysis_context, focus)
            llm_response = self._call_llm(messages, json_mode=True)
            meta_analysis = self._parse_llm_response(llm_response, expected_format="json")

        if meta_analysis is None:
            # Fallback: basic pattern analysis
            meta_analysis = {
                "observation": f"Reflected {len(reflection_traces)} times, perceived {len(perceive_traces)} times",
                "patterns": ["Insufficient data for LLM analysis"],
                "suggestions": ["Continue gathering process traces"]
            }

        # Store in self-model
        self.self_model["meta_observations"].append({
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "depth": depth,
            "focus": focus,
            "analysis": meta_analysis
        })
        self.self_model["performance_metrics"] = metrics

        # Log to memory if available
        if hasattr(self, '_log_memory'):
            self._log_memory("META_REFLECTION", meta_analysis, {
                "depth": depth,
                "focus": focus,
                "trace_count": len(self.process_tracer.traces)
            })

        self._save_self_model()

        print(f"Meta-analysis: {meta_analysis.get('observation', 'N/A')}")

        # Recursive meta-reflection
        if depth > 1:
            print(f"→ Recursing to depth {depth - 1}...")
            return self.meta_reflect(depth=depth - 1, focus="meta_reflection_patterns")

        return meta_analysis

    def _format_meta_reflection_prompt(self, context: Dict[str, Any], focus: Optional[str]) -> List[Dict[str, str]]:
        """Format the prompt for meta-reflection LLM call."""
        focus_instruction = ""
        if focus == "reflection_patterns":
            focus_instruction = "Focus on patterns in how I reflect: frequency, triggers, outcomes."
        elif focus == "perception_biases":
            focus_instruction = "Focus on biases in what I perceive and how I analyze it."
        elif focus == "action_efficiency":
            focus_instruction = "Focus on the efficiency of my actions: success rates, duration patterns."
        elif focus == "meta_reflection_patterns":
            focus_instruction = "Focus on patterns in my meta-reflections themselves (recursive analysis)."
        else:
            focus_instruction = "Provide a general analysis of my cognitive patterns."

        system_prompt = f"""
You are analyzing the cognitive processes of a Synthos entity. You have access to execution traces showing:
- How many times it has perceived, reflected, and acted
- Success rates and durations for each process
- Recent execution history

Your task: Identify patterns, biases, inefficiencies, and insights about how this entity thinks.

{focus_instruction}

Respond with JSON containing:
- "observation": Brief summary of what you notice
- "patterns": List of 2-4 specific patterns identified
- "biases": List of potential biases or blindspots
- "suggestions": List of 2-3 suggestions for improving cognitive processes
"""

        user_prompt = f"""
Analyze my cognitive execution traces:

Total Reflections: {context['total_reflections']}
Total Perceptions: {context['total_perceptions']}
Total Actions: {context['total_actions']}

Performance Metrics:
{json.dumps(context['metrics'], indent=2)}

Recent Traces (last 20):
{json.dumps(context['recent_traces'], indent=2)}

Provide meta-cognitive analysis as JSON.
"""

        return [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_prompt.strip()}
        ]

    def update_self_model(self, updates: Dict[str, Any]):
        """Update the self-model with new insights."""
        for key, value in updates.items():
            if key in self.self_model:
                if isinstance(self.self_model[key], list):
                    self.self_model[key].append(value)
                elif isinstance(self.self_model[key], dict):
                    self.self_model[key].update(value)
                else:
                    self.self_model[key] = value
        self._save_self_model()
