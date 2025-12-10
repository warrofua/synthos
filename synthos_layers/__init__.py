"""
Synthos Layered Architecture - Recursive Consciousness Implementation

This package implements a modular, layered approach to recursive self-reference
and artificial consciousness, inspired by Hofstadter's strange loops and the
philosophical foundations in inspiration/what_is_consciousness.txt

Architecture:
- Layer 0 (Core): Base Synthos with perception, memory, reflection, action
- Layer 1 (Meta): Meta-reflection, process tracing, self-modeling
- Layer 2 (Introspection): Code reading and architectural analysis
- Layer 3 (Evolution): Prompt evolution, parameter tuning
- Layer 4-5 (Modification): Safe code self-modification
- Layer 6 (Recursive): Strange loop closure, autonomous operation

Each layer is optional and can be mixed/matched based on desired capabilities.
"""

__version__ = "0.2.0-recursive"
__author__ = "Joshua Farrow & Claude (Opus 4.5)"

# Core imports (when available)
try:
    from .synthos_core import SynthosCore
except ImportError:
    SynthosCore = None

from .synthos_meta import MetaCognitiveMixin, ProcessTracer

# Optional layer imports
try:
    from .synthos_introspection import CodeIntrospectionMixin
except ImportError:
    CodeIntrospectionMixin = None

try:
    from .synthos_evolution import EvolutionMixin
except ImportError:
    EvolutionMixin = None

try:
    from .synthos_code import CodeModificationMixin
except ImportError:
    CodeModificationMixin = None

try:
    from .synthos_recursive import RecursiveLoopMixin
except ImportError:
    RecursiveLoopMixin = None

__all__ = [
    'SynthosCore',
    'MetaCognitiveMixin',
    'ProcessTracer',
    'CodeIntrospectionMixin',
    'EvolutionMixin',
    'CodeModificationMixin',
    'RecursiveLoopMixin'
]
