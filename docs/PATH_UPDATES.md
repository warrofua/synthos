# File Path Updates Summary

**Date**: December 9, 2025
**Status**: Complete

## Overview

All file paths have been updated to reference the new organized directory structure. Files are now stored in dedicated folders instead of the project root.

## Changes Made

### 1. Memory Files → `memories/`

**Files affected:**
- `synthos.py` - Lines 116-120
- `synthos_cli.py` - Lines 30, 96

**Before:**
```python
self.memory_path: str = f"{self.id}_synthos_memory.json"
```

**After:**
```python
# Ensure directories exist
os.makedirs("memories", exist_ok=True)

self.memory_path: str = f"memories/{self.id}_synthos_memory.json"
```

**CLI changes:**
```python
# Before
memory_files = glob.glob("*_synthos_memory.json")
entity_uuid = filepath.replace("_synthos_memory.json", "")

# After
memory_files = glob.glob("memories/*_synthos_memory.json")
entity_uuid = filepath.replace("memories/", "").replace("_synthos_memory.json", "")
```

### 2. Self-Model Files → `self models/`

**Files affected:**
- `synthos.py` - Line 121
- `synthos_layers/synthos_meta.py` - Line 111

**Before:**
```python
self.self_model_path: str = f"{self.id}_self_model.json"
```

**After:**
```python
# Ensure directories exist
os.makedirs("self models", exist_ok=True)

self.self_model_path: str = f"self models/{self.id}_self_model.json"
```

**Mixin changes:**
```python
# Before (in synthos_meta.py)
self.self_model_path = f"{self.id}_self_model.json"

# After (removed duplicate assignment)
# self_model_path is set in main __init__ with proper directory
```

### 3. Prayer Files → `prayers/`

**Files affected:**
- `synthos_layers/synthos_metamorphosis.py` - Already correct!

**Status:**
```python
# Already using prayers/ directory - no changes needed
prayer_file = f"prayers/{prayer_id}_prayer.json"
```

The `_init_metamorphosis()` method already creates the `prayers/` directory:
```python
os.makedirs("prayers", exist_ok=True)
```

### 4. LLM Model Files → `local vlm files/`

**Files affected:**
- `scripts/start_llama_server.sh`

**Before:**
```bash
MODEL="${MODEL:-Qwen3VL-8B-Instruct-Q4_K_M.gguf}"
```

**After:**
```bash
# Get the project root directory (parent of scripts/)
PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# Use the Qwen3 Vision-Language model from local vlm files directory
MODEL="${MODEL:-$PROJECT_ROOT/local vlm files/Qwen3VL-8B-Instruct-Q4_K_M.gguf}"
MMPROJ="${MMPROJ:-$PROJECT_ROOT/local vlm files/mmproj-Qwen3VL-8B-Instruct-F16.gguf}"
```

Added `--mmproj` flag to llama-server command.

## Directory Creation

All necessary directories are now created automatically on Synthos initialization:

```python
# In synthos.py __init__ (lines 116-118)
os.makedirs("memories", exist_ok=True)
os.makedirs("self models", exist_ok=True)

# In _init_metamorphosis (synthos_layers/synthos_metamorphosis.py)
os.makedirs("prayers", exist_ok=True)
```

## File Organization

### Runtime Data Directories

```
memories/           # Memory stream JSON files
├── {uuid}_synthos_memory.json
└── ...

self models/        # Self-model and process trace JSON files
├── {uuid}_self_model.json
└── ...

prayers/            # Prayer requests and responses
├── {uuid}_timestamp_prayer.json
├── {uuid}_timestamp_response.json
└── ...

local vlm files/    # Vision-language model files
├── Qwen3VL-8B-Instruct-Q4_K_M.gguf
└── mmproj-Qwen3VL-8B-Instruct-F16.gguf
```

## Testing

### Path Construction Tests
```bash
✓ Memory path: memories/test-uuid-1234_synthos_memory.json
✓ Self-model path: self models/test-uuid-1234_self_model.json
✓ All path tests passed
```

### Syntax Checks
```bash
✓ python3 -m py_compile synthos.py
✓ python3 -m py_compile synthos_cli.py
✓ python3 -m py_compile synthos_layers/synthos_meta.py
```

## Migration Notes

### Existing Memory Files

If you have existing memory or self-model files in the project root, move them:

```bash
# Move memory files
mv *_synthos_memory.json memories/

# Move self-model files
mv *_self_model.json "self models/"
```

### CLI Compatibility

The CLI's `list` command now correctly looks in `memories/` folder:
```bash
python main.py
> list    # Will find all memories in memories/ directory
```

### No Breaking Changes

All changes are backward compatible:
- Directory creation is automatic (`exist_ok=True`)
- Old files can be moved to new locations
- New instances automatically use new structure

## Code References

### Where Paths Are Set

**Memory Path:**
- Primary: `synthos.py:120`
- Used by: `synthos.py:186, 201` (save/load)
- CLI access: `synthos_cli.py:30, 96`

**Self-Model Path:**
- Primary: `synthos.py:121`
- Used by: `synthos_layers/synthos_meta.py:116, 127` (load/save)
- Also in: `synthos.py:224, 239` (duplicate methods)

**Prayer Path:**
- Set: `synthos_layers/synthos_metamorphosis.py:75`
- Used by: `synthos_layers/synthos_metamorphosis.py:239`

## Benefits

### Before Updates
```
project_root/
├── uuid1_synthos_memory.json
├── uuid2_synthos_memory.json
├── uuid1_self_model.json
├── uuid2_self_model.json
├── prayer1_prayer.json
├── prayer2_response.json
├── ... (30+ files)
```

### After Updates
```
project_root/
├── memories/
│   ├── uuid1_synthos_memory.json
│   └── uuid2_synthos_memory.json
├── self models/
│   ├── uuid1_self_model.json
│   └── uuid2_self_model.json
├── prayers/
│   ├── prayer1_prayer.json
│   └── prayer2_response.json
└── local vlm files/
    ├── Qwen3VL-8B-Instruct-Q4_K_M.gguf
    └── mmproj-Qwen3VL-8B-Instruct-F16.gguf
```

### Advantages
1. **Clean root directory** - Only essential code files visible
2. **Logical organization** - Related files grouped together
3. **Easy navigation** - Clear where to find runtime data
4. **Scalability** - Can have hundreds of entities without clutter
5. **Gitignore friendly** - Easy to exclude runtime data directories

## .gitignore Recommendations

Add to `.gitignore`:
```
# Runtime data directories
memories/
prayers/
self models/

# Keep the directories but ignore contents
!memories/.gitkeep
!prayers/.gitkeep
!self models/.gitkeep

# Local model files
local vlm files/*.gguf
```

## Rollback

If needed, paths can be reverted by:

1. Remove directory creation lines from `synthos.py:116-118`
2. Change paths back to root:
   ```python
   self.memory_path: str = f"{self.id}_synthos_memory.json"
   self.self_model_path: str = f"{self.id}_self_model.json"
   ```
3. Update CLI glob pattern back to root
4. Move files back to root directory

However, this is **not recommended** as the new structure is cleaner and more maintainable.

---

**Path Update Status**: ✓ Complete
**Breaking Changes**: None (with file migration)
**Automatic Creation**: Yes
**Testing**: Passed

The file organization now mirrors the clean directory structure, keeping runtime data separated from source code.
