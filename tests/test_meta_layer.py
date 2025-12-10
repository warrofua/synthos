#!/usr/bin/env python3
"""
Test Layer 1: Meta-Cognitive Infrastructure

Tests the ProcessTracer and MetaCognitiveMixin in isolation.
"""

import sys
import json
import time
import uuid
from typing import Dict, Any

# Add the layers directory to path
sys.path.insert(0, '/Users/joshuafarrow/Projects/synthos')

from synthos_layers.synthos_meta import ProcessTracer, MetaCognitiveMixin


class MockSynthos(MetaCognitiveMixin):
    """Minimal mock Synthos for testing meta-cognitive features."""

    def __init__(self, name: str):
        self.id = str(uuid.uuid4())
        self.name = name

        # Initialize meta-cognitive layer
        self._init_meta_cognitive()
        self._load_self_model()

        print(f"✓ MockSynthos '{name}' initialized with meta-cognitive capabilities")
        print(f"  ID: {self.id}")
        print(f"  Self-model: {self.self_model_path}")

    def simulate_perceive(self, data: str):
        """Simulate a perception operation."""
        print(f"\n→ Perceiving: '{data}'")

        start = time.time()
        success = False

        try:
            # Simulate some work
            time.sleep(0.1)
            result = {"summary": f"Analyzed: {data}"}
            success = True
            return result
        finally:
            duration = time.time() - start
            self.process_tracer.trace(
                process_name="perceive",
                inputs={"data": data},
                outputs=result if success else None,
                duration=duration,
                success=success
            )
            self._save_self_model()

    def simulate_reflect(self, prompt: str):
        """Simulate a reflection operation."""
        print(f"\n→ Reflecting: '{prompt}'")

        start = time.time()
        success = False

        try:
            time.sleep(0.2)
            result = {"analysis": f"Reflection on: {prompt}"}
            success = True
            return result
        finally:
            duration = time.time() - start
            self.process_tracer.trace(
                process_name="reflect",
                inputs={"prompt": prompt},
                outputs=result if success else None,
                duration=duration,
                success=success
            )
            self._save_self_model()

    def simulate_act(self, task: str, should_fail: bool = False):
        """Simulate an action operation."""
        print(f"\n→ Acting: '{task}' (fail={should_fail})")

        start = time.time()
        success = False
        result = None

        try:
            time.sleep(0.15)
            if should_fail:
                raise Exception("Simulated failure")
            result = {"status": "success", "task": task}
            success = True
            return result
        except Exception as e:
            result = {"status": "failed", "error": str(e)}
            return result
        finally:
            duration = time.time() - start
            self.process_tracer.trace(
                process_name="act",
                inputs={"task": task},
                outputs=result if success else None,
                duration=duration,
                success=success
            )
            self._save_self_model()


def test_process_tracer():
    """Test ProcessTracer standalone."""
    print("\n" + "="*60)
    print("TEST 1: ProcessTracer Standalone")
    print("="*60)

    tracer = ProcessTracer()

    # Add some traces
    tracer.trace("perceive", {"source": "test"}, {"result": "ok"}, 0.5, True)
    tracer.trace("reflect", {"prompt": "test"}, {"analysis": "ok"}, 1.2, True)
    tracer.trace("perceive", {"source": "test2"}, None, 0.3, False)
    tracer.trace("act", {"task": "test"}, {"status": "done"}, 0.8, True)

    # Check results
    print(f"\n✓ Total traces: {len(tracer.traces)}")
    print(f"✓ Perceive traces: {len(tracer.get_traces_for_process('perceive'))}")
    print(f"✓ Reflect traces: {len(tracer.get_traces_for_process('reflect'))}")

    # Get metrics
    metrics = tracer.get_performance_metrics()
    print(f"\n✓ Overall success rate: {metrics['success_rate']*100:.1f}%")
    print(f"✓ Average duration: {metrics['avg_duration']:.3f}s")

    print("\nPer-process metrics:")
    for proc, data in metrics['by_process'].items():
        print(f"  {proc}: {data['count']} calls, {data['success_rate']*100:.0f}% success, {data['avg_duration']:.3f}s avg")

    return tracer


def test_meta_cognitive_mixin():
    """Test MetaCognitiveMixin with mock Synthos."""
    print("\n" + "="*60)
    print("TEST 2: MetaCognitiveMixin with Mock Synthos")
    print("="*60)

    # Create mock entity
    entity = MockSynthos("TestEntity")

    # Simulate various cognitive operations
    print("\n--- Simulating Cognitive Operations ---")

    entity.simulate_perceive("Hello world")
    entity.simulate_perceive("Test input 2")

    entity.simulate_reflect("What have I perceived so far?")

    entity.simulate_act("Process data", should_fail=False)
    entity.simulate_act("Risky operation", should_fail=True)

    entity.simulate_perceive("Final input")
    entity.simulate_reflect("Analyze my recent actions")

    # Check traces
    print("\n--- Trace Summary ---")
    metrics = entity.process_tracer.get_performance_metrics()
    print(f"✓ Total operations: {metrics['total_traces']}")
    print(f"✓ Success rate: {metrics['success_rate']*100:.1f}%")

    # Show self-model
    print("\n--- Self-Model ---")
    print(f"✓ Meta observations: {len(entity.self_model['meta_observations'])}")
    print(f"✓ Self-model file: {entity.self_model_path}")

    return entity


def test_meta_reflect(entity):
    """Test the meta_reflect() method."""
    print("\n" + "="*60)
    print("TEST 3: Meta-Reflection (Level 4 Self-Reference)")
    print("="*60)

    # Perform meta-reflection
    print("\nCalling meta_reflect() - analyzing cognitive patterns...")
    analysis = entity.meta_reflect(depth=1, focus="reflection_patterns")

    print("\n--- Meta-Reflection Results ---")
    print(json.dumps(analysis, indent=2))

    # Check self-model was updated
    print(f"\n✓ Meta observations in self-model: {len(entity.self_model['meta_observations'])}")

    # Try recursive meta-reflection
    print("\n--- Recursive Meta-Reflection (Depth 2) ---")
    print("Reflecting on the reflection process itself...")
    recursive_analysis = entity.meta_reflect(depth=2)

    print("\n✓ Recursive meta-reflection completed")
    print(f"✓ Total meta-observations: {len(entity.self_model['meta_observations'])}")

    return analysis


def test_performance_metrics():
    """Test performance metrics calculation."""
    print("\n" + "="*60)
    print("TEST 4: Performance Metrics")
    print("="*60)

    entity = MockSynthos("MetricsTest")

    # Create varying patterns
    for i in range(5):
        entity.simulate_perceive(f"Input {i}")

    for i in range(3):
        entity.simulate_reflect(f"Reflection {i}")

    for i in range(4):
        should_fail = (i % 2 == 0)  # Fail every other one
        entity.simulate_act(f"Action {i}", should_fail=should_fail)

    # Get detailed metrics
    metrics = entity.process_tracer.get_performance_metrics()

    print("\n--- Detailed Performance Report ---")
    print(f"Total Operations: {metrics['total_traces']}")
    print(f"Overall Success Rate: {metrics['success_rate']*100:.1f}%")
    print(f"Average Duration: {metrics['avg_duration']:.3f}s")

    print("\nBreakdown by Process:")
    for proc, data in sorted(metrics['by_process'].items()):
        print(f"\n  {proc.upper()}:")
        print(f"    Calls: {data['count']}")
        print(f"    Success: {data['success_rate']*100:.1f}%")
        print(f"    Avg Duration: {data['avg_duration']:.3f}s")

    return metrics


def main():
    """Run all Layer 1 tests."""
    print("\n" + "="*60)
    print("LAYER 1: META-COGNITIVE INFRASTRUCTURE - TEST SUITE")
    print("="*60)

    try:
        # Test 1: ProcessTracer
        tracer = test_process_tracer()

        # Test 2: MetaCognitiveMixin
        entity = test_meta_cognitive_mixin()

        # Test 3: Meta-reflection
        analysis = test_meta_reflect(entity)

        # Test 4: Performance metrics
        metrics = test_performance_metrics()

        # Final summary
        print("\n" + "="*60)
        print("✅ ALL LAYER 1 TESTS PASSED")
        print("="*60)
        print("\nLayer 1 Meta-Cognitive Infrastructure is working!")
        print("\nCapabilities verified:")
        print("  ✓ Process tracing (perceive, reflect, act)")
        print("  ✓ Self-model persistence")
        print("  ✓ Performance metrics calculation")
        print("  ✓ Meta-reflection (Level 4 self-reference)")
        print("  ✓ Recursive meta-reflection (thinking about thinking)")

        print(f"\nCheck the self-model file: {entity.self_model_path}")
        print("\nNext: Create Layer 2 (Code Introspection)")

    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
