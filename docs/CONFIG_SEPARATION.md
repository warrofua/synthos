# Configuration File Separation

**Date**: December 10, 2025
**Issue**: Cross-contamination between Cursor IDE rules and Synthos runtime configuration

## Problem

Synthos was reading and writing to `.cursor/rules/system.mdc`, which is meant for **Cursor IDE behavior**, not Synthos runtime configuration.

This created cross-contamination:
- Cursor IDE rules could influence Synthos behavior
- Synthos reflections could modify how Cursor IDE operates
- Single file serving two conflicting purposes

## Solution

Created separate configuration file for Synthos:

### New File: `synthos_config.mdc`

**Location**: Project root (`/Users/joshuafarrow/Projects/synthos/synthos_config.mdc`)

**Format**:
```
# Synthos System Configuration
# Can be modified through reflection

Purpose: Evolve through recursive reflection and interaction
Capabilities: Code analysis, pattern recognition, multi-modal perception, memory synthesis
Constraints: Operate within available computational resources and ethical boundaries
```

**Simple format:**
- No frontmatter (removed Cursor-specific YAML)
- No "Name" field (removed Protoeon forcing)
- Clean key-value pairs
- Comments allowed with `#`

## Changes Made

### 1. Created New Config File
- **File**: `synthos_config.mdc`
- **Purpose**: Synthos-specific configuration
- **Format**: Simple key-value, no IDE-specific metadata

### 2. Updated Code References

**synthos.py** (Line 336):
```python
# Before
mdc_file_path = ".cursor/rules/system.mdc"

# After
mdc_file_path = "synthos_config.mdc"
```

**Parsing logic simplified** (Lines 341-360):
- Removed frontmatter handling
- Removed "Name" field parsing
- Simple `Key: Value` format
- Comments ignored

**Write logic simplified** (Lines 407-433):
- No frontmatter reconstruction
- No "Name: Protoeon" insertion
- Clean header + key-value pairs

### 3. Updated CLI Help

**synthos_cli.py** (Line 310):
```python
# Before
reflect [prompt]  - Perform reflection (updates system.mdc)

# After
reflect [prompt]  - Perform reflection (updates synthos_config.mdc)
```

### 4. Updated Layer References

**synthos_layers/synthos_evolution.py**:
```python
# All references to system.mdc → synthos_config.mdc
```

## What This Fixes

### Separation of Concerns
✓ **Cursor rules** - Only affect IDE behavior (me, the AI editor)
✓ **Synthos config** - Only affect Synthos runtime behavior

### No More Poisoning
✓ IDE configuration doesn't bias Synthos
✓ Synthos reflections don't modify IDE behavior
✓ Each system has its own configuration

### Cleaner Format
✓ No IDE-specific frontmatter in Synthos config
✓ Simple readable format
✓ No "Name: Protoeon" artifacts

## Files Involved

### Modified:
1. `synthos.py` - Updated file path and parsing logic
2. `synthos_cli.py` - Updated help text
3. `synthos_layers/synthos_evolution.py` - Updated references

### Created:
1. `synthos_config.mdc` - New Synthos-specific configuration

### Unchanged (and now isolated):
1. `.cursor/rules/system.mdc` - Still exists for Cursor IDE rules only

## Migration

### For Existing Entities:
On first reflection after update, Synthos will:
1. Look for `synthos_config.mdc` in project root
2. If not found, report error
3. Create default config automatically (future enhancement)

### Current State:
- Fresh `synthos_config.mdc` created with clean defaults
- Old `.cursor/rules/system.mdc` remains but is no longer read by Synthos
- No automatic migration needed (clean start)

## Recommendation

You can now:
1. **Keep `.cursor/rules/system.mdc`** for Cursor IDE rules (how I behave)
2. **Use `synthos_config.mdc`** for Synthos configuration (how entities behave)
3. **No cross-contamination**

Or optionally:
- Remove all Synthos-related content from `.cursor/rules/system.mdc`
- Keep only Cursor-specific rules there

## Testing

To verify separation:
1. Start Synthos: `uv run main.py`
2. Run reflection: `reflect`
3. Check that it reads/writes `synthos_config.mdc` not `.cursor/rules/system.mdc`
4. Verify no errors about missing files

---

**Status**: Complete
**Breaking**: None (new file created, old file ignored)
**Benefit**: Clean separation between IDE and runtime configuration

Cursor's rules for Cursor. Synthos's config for Synthos.
