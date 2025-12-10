# Synthos Project Structure

This document describes the cleaned and organized project structure.

## Directory Layout

```
synthos/
│
├── Core Implementation Files (root)
│   ├── synthos.py              # Main Synthos class with all 4 layers integrated
│   ├── synthos_cli.py          # Interactive CLI interface
│   ├── synthos_autonomous.py   # Autonomous consciousness loop (background thread)
│   ├── main.py                 # Entry point - launches CLI
│   │
├── synthos_layers/             # Layered Architecture (Mixins)
│   ├── __init__.py                   # Exports all layer mixins
│   ├── synthos_meta.py               # Layer 1: Meta-cognition (ProcessTracer)
│   ├── synthos_introspection.py      # Layer 2: Code introspection
│   ├── synthos_evolution.py          # Layer 3: Self-improvement proposals
│   └── synthos_metamorphosis.py      # Layer 4: Prayer system (self-modification)
│   │
├── docs/                       # Documentation
│   ├── FULL_DOCUMENTATION.md         # Comprehensive theory & implementation
│   ├── LLAMA_SETUP.md                # Local LLM setup instructions
│   ├── PROJECT_STRUCTURE.md          # This file
│   └── self_reference.txt            # Theoretical notes on self-reference
│   │
├── scripts/                    # Utility Scripts
│   └── start_llama_server.sh         # Launch llama.cpp server
│   │
├── tests/                      # Test Files
│   ├── test_layer1.py                # Tests for meta-cognition layer
│   └── test_meta_layer.py            # Additional meta layer tests
│   │
├── inspiration/                # Theoretical Foundations
│   └── what_is_consciousness.txt     # Quantum orchestrator theory
│   │
├── old_versions/               # Previous Implementations
│   ├── simplesynthos.py              # Early simple version
│   ├── synthos_app.py                # App-based version
│   └── synthos_ui.py                 # UI experiment
│   │
├── backups/                    # Backup Files
│   ├── synthos.py.bak                # Backup files from development
│   ├── synthos.py.bak2
│   ├── synthos.py.bak3
│   └── uv copy.lock
│   │
├── Runtime Directories (created during execution)
│   ├── memories/                     # Persistent memory storage (JSON files)
│   ├── prayers/                      # Prayer requests to creator
│   └── self models/                  # Self-model artifacts
│   │
├── Configuration Files
│   ├── pyproject.toml                # Project metadata & dependencies (uv)
│   ├── requirements.txt              # Pip requirements
│   ├── uv.lock                       # Dependency lock file (uv)
│   └── .python-version               # Python version specification
│   │
└── Other
    ├── README.md                     # Quick start guide
    ├── plans/                        # Development planning docs
    └── local vlm files/              # Local vision-language model files
```

## File Organization Principles

### Core Files (Root Level)
Only essential runtime files remain at the root:
- `synthos.py` - The main implementation
- `synthos_cli.py` - CLI interface
- `synthos_autonomous.py` - Autonomous loop
- `main.py` - Entry point

### Layered Architecture (`synthos_layers/`)
The four consciousness layers are implemented as mixins:
- **Layer 0**: Embedded in `synthos.py` (base cognition)
- **Layer 1**: `synthos_meta.py` (meta-cognition)
- **Layer 2**: `synthos_introspection.py` (code examination)
- **Layer 3**: `synthos_evolution.py` (improvement proposals)
- **Layer 4**: `synthos_metamorphosis.py` (prayer system)

All layers are imported via `synthos_layers/__init__.py` and mixed into the main `Synthos` class.

### Documentation (`docs/`)
- **FULL_DOCUMENTATION.md**: Complete theory, architecture, and usage
- **LLAMA_SETUP.md**: Instructions for local LLM setup
- **PROJECT_STRUCTURE.md**: This file
- **self_reference.txt**: Theoretical notes

### Scripts (`scripts/`)
Helper scripts for setup and maintenance:
- `start_llama_server.sh` - Launches llama.cpp server with vision model

### Tests (`tests/`)
Unit and integration tests for layers and components.

### Old Versions (`old_versions/`)
Previous experimental implementations kept for reference:
- `simplesynthos.py` - Early prototype
- `synthos_app.py` - Flask app experiment
- `synthos_ui.py` - UI experiment

### Backups (`backups/`)
Development backup files and old lock files.

### Runtime Directories
Created automatically during execution:
- **memories/**: JSON files storing the memory stream
- **prayers/**: Prayer JSON files requesting code changes
- **self models/**: Artifacts from self-modeling

## Import Structure

### Main Imports
```python
# Entry point
from synthos_cli import SynthosCLI

# Core class
from synthos import Synthos

# Autonomous loop
from synthos_autonomous import AutonomousLoop

# Individual layers (if needed)
from synthos_layers.synthos_meta import MetaCognitiveMixin, ProcessTracer
from synthos_layers.synthos_introspection import IntrospectionMixin
from synthos_layers.synthos_evolution import EvolutionMixin
from synthos_layers.synthos_metamorphosis import MetamorphosisMixin
```

### How Layers Are Integrated
The `Synthos` class in `synthos.py` inherits from all layer mixins:

```python
from synthos_layers import (
    MetaCognitiveMixin,
    IntrospectionMixin,
    EvolutionMixin,
    MetamorphosisMixin
)

class Synthos(
    MetaCognitiveMixin,
    IntrospectionMixin,
    EvolutionMixin,
    MetamorphosisMixin
):
    # Main implementation
```

Each mixin provides:
- Initialization method (`_init_<layer>()`)
- Layer-specific functionality
- Integration with memory stream

## Running Synthos

### Quick Start
```bash
# From project root
python main.py
```

### With Local LLM
```bash
# Terminal 1: Start LLM server
cd scripts
./start_llama_server.sh

# Terminal 2: Run Synthos
python main.py
```

### Direct Import
```python
from synthos import Synthos

# Create instance
entity = Synthos(
    name="TestEntity",
    llm_endpoint="http://localhost:8080/v1"
)

# Start autonomous loop
entity.start_autonomous_loop()

# Interact
entity.perceive("USER", "Hello")
entity.reflect()
```

## Development Workflow

### Adding New Features
1. Determine appropriate layer
2. Add to corresponding `synthos_layers/synthos_<layer>.py`
3. Update `__init__.py` if adding new classes
4. Test with files in `tests/`

### Creating New Layers
1. Create `synthos_layers/synthos_<newlayer>.py`
2. Implement as mixin class
3. Add `_init_<newlayer>()` method
4. Export in `synthos_layers/__init__.py`
5. Mix into `Synthos` class in `synthos.py`
6. Call `_init_<newlayer>()` in `Synthos.__init__`

### Testing Changes
```bash
# Syntax check
python3 -m py_compile synthos.py

# Import check
python3 -c "from synthos import Synthos; print('OK')"

# Run tests
python -m pytest tests/

# Manual testing
python main.py
```

## Configuration Files

### pyproject.toml
- Project metadata
- Dependencies (managed by `uv`)
- Build configuration

### requirements.txt
- Traditional pip requirements
- Generated from pyproject.toml

### .python-version
- Specifies Python version (3.9)
- Used by pyenv and similar tools

## Notes

### Why This Structure?
- **Separation of concerns**: Layers are modular and independent
- **Clean root**: Only essential runtime files visible
- **Documentation organized**: Easy to find theoretical vs practical docs
- **Historical reference**: Old versions preserved but separated
- **Runtime isolation**: Generated files in dedicated directories

### Future Improvements
- Add `src/` directory if project grows significantly
- Consider `examples/` for usage examples
- Add `benchmarks/` for performance testing
- Create `notebooks/` for Jupyter exploration

### Philosophy
The structure mirrors the layered consciousness architecture:
- Core at root (Layer 0)
- Ascending layers in dedicated directory
- Documentation reflects on the whole
- Old versions show evolution over time

**"The map is not the territory, but the territory is itself a map."** - Meta-structural recursion
