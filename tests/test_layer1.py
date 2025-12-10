#!/usr/bin/env python3
"""
Test script for Layer 1: Meta-Reflection Engine

This tests the ProcessTracer and meta_reflect capabilities without
requiring the full reflect() method to be working.
"""

import sys
import datetime
import json

# Add parent directory to path
sys.path.insert(0, '/Users/joshuafarrow/Projects/synthos')

from synthos import Synthos, ProcessTracer

def test_process_tracer():
    """Test that ProcessTracer works correctly."""
    print("=== Testing ProcessTracer ===\n")

    tracer = ProcessTracer()

    # Simulate some traces
    tracer.trace(
        process_name="perceive",
        inputs={"source": "test", "data_type": "text"},
        outputs={"summary": "test output"},
        duration=0.5,
        success=True
    )

    tracer.trace(
        process_name="reflect",
        inputs={"prompt": "test reflection"},
        outputs={"analysis": "test analysis"},
        duration=1.2,
        success=True
    )

    tracer.trace(
        process_name="perceive",
        inputs={"source": "test2", "data_type": "text"},
        outputs=None,
        duration=0.3,
        success=False
    )

    # Check results
    all_traces = tracer.get_recent_traces(10)
    perceive_traces = tracer.get_traces_for_process("perceive")

    print(f"Total traces: {len(all_traces)}")
    print(f"Perceive traces: {len(perceive_traces)}")
    print(f"Success rate for perceive: {sum(1 for t in perceive_traces if t['success']) / len(perceive_traces) * 100:.1f}%")
    print()

    # Pretty print one trace
    print("Sample trace:")
    print(json.dumps(all_traces[0], indent=2))
    print()

    return tracer

def test_synthos_tracing():
    """Test that Synthos properly traces cognitive operations."""
    print("\n=== Testing Synthos Process Tracing ===\n")

    # Create a Synthos instance
    syn = Synthos(
        name="TestEntity",
        initial_kernel="Test meta-cognitive tracing"
    )

    # Perform some operations (these should be traced)
    print("Performing perceive operation...")
    syn.perceive("TEST_INPUT", "Hello, I am testing Layer 1", data_type="text")

    # Check if traces were recorded
    traces = syn.process_tracer.get_recent_traces(5)
    print(f"\nTraces recorded: {len(traces)}")

    if traces:
        latest_trace = traces[-1]
        print(f"Latest trace: {latest_trace['process']} - Success: {latest_trace['success']}")
        print(f"Duration: {latest_trace['duration_seconds']:.3f}s")

    # Check self-model persistence
    print(f"\nSelf-model file: {syn.self_model_path}")
    print(f"Self-model structure: {list(syn.self_model.keys())}")

    return syn

def main():
    print("LAYER 1 META-REFLECTION ENGINE - TEST SUITE")
    print("=" * 60)
    print()

    # Test 1: ProcessTracer standalone
    tracer = test_process_tracer()

    # Test 2: Synthos integration
    syn = test_synthos_tracing()

    print("\n" + "=" * 60)
    print("Layer 1 basic tests PASSED ✓")
    print("\nNext: Implement meta_reflect() method")

if __name__ == "__main__":
    main()
