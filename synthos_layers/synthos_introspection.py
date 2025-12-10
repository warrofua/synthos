"""
LAYER 2: CODE INTROSPECTION

Enables Synthos to read and analyze its own source code.
This is critical for Level 5 self-reference: understanding its own implementation.
"""

import json
import os
import ast
from typing import Dict, Any, List, Optional
import datetime


class CodeIntrospectionMixin:
    """
    Mixin that adds code introspection capabilities to Synthos.

    Provides:
    - read_own_source() - Read the source code files
    - analyze_own_code() - Use LLM to analyze implementation
    - introspect() - High-level method combining reading + analysis
    """

    def read_own_source(self, target: str = "main") -> Dict[str, Any]:
        """
        Read Synthos source code files.

        Args:
            target: What to read - "main" (synthos.py), "all", or specific file path

        Returns:
            Dictionary with file contents and metadata
        """
        result = {
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "target": target,
            "files": {}
        }

        if target == "main":
            files_to_read = ["synthos.py"]
        elif target == "all":
            files_to_read = [
                "synthos.py",
                "synthos_cli.py",
                "synthos_layers/synthos_meta.py",
                "synthos_layers/synthos_introspection.py"
            ]
        else:
            # Specific file path
            files_to_read = [target]

        for filepath in files_to_read:
            try:
                if os.path.exists(filepath):
                    with open(filepath, 'r') as f:
                        content = f.read()
                        result["files"][filepath] = {
                            "content": content,
                            "lines": len(content.splitlines()),
                            "size_bytes": len(content.encode('utf-8'))
                        }
                else:
                    result["files"][filepath] = {
                        "error": "File not found"
                    }
            except Exception as e:
                result["files"][filepath] = {
                    "error": str(e)
                }

        return result

    def analyze_own_code(self, code_data: Dict[str, Any], focus: Optional[str] = None) -> Dict[str, Any]:
        """
        Use LLM to analyze the source code.

        Args:
            code_data: Output from read_own_source()
            focus: Optional focus area ("cognitive_architecture", "limitations", "capabilities")

        Returns:
            LLM analysis of the code
        """
        if not hasattr(self, 'llm_client') or not self.llm_client:
            return {
                "error": "LLM client not available for code analysis",
                "fallback": "Code introspection requires LLM"
            }

        # Prepare code summary for LLM
        code_summary = {}
        total_lines = 0
        for filepath, data in code_data.get("files", {}).items():
            if "error" not in data:
                code_summary[filepath] = {
                    "lines": data["lines"],
                    "size_kb": data["size_bytes"] / 1024
                }
                total_lines += data["lines"]

        # For analysis, we'll focus on key sections rather than sending all code
        # Extract class definitions and method signatures using AST
        structural_info = self._extract_code_structure(code_data)

        messages = self._format_code_analysis_prompt(
            structural_info=structural_info,
            code_summary=code_summary,
            total_lines=total_lines,
            focus=focus
        )

        llm_response = self._call_llm(messages, json_mode=True)
        analysis = self._parse_llm_response(llm_response, expected_format="json")

        return analysis

    def _extract_code_structure(self, code_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract structural information from code using AST parsing."""
        structure = {
            "classes": [],
            "functions": [],
            "imports": []
        }

        for filepath, data in code_data.get("files", {}).items():
            if "content" not in data:
                continue

            try:
                tree = ast.parse(data["content"])

                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        methods = [m.name for m in node.body if isinstance(m, ast.FunctionDef)]
                        structure["classes"].append({
                            "name": node.name,
                            "file": filepath,
                            "methods": methods,
                            "method_count": len(methods)
                        })
                    elif isinstance(node, ast.FunctionDef) and not isinstance(node, ast.AsyncFunctionDef):
                        # Only top-level functions (not methods)
                        if not any(isinstance(parent, ast.ClassDef) for parent in ast.walk(tree)):
                            structure["functions"].append({
                                "name": node.name,
                                "file": filepath
                            })
                    elif isinstance(node, ast.Import):
                        for alias in node.names:
                            structure["imports"].append(alias.name)
                    elif isinstance(node, ast.ImportFrom):
                        if node.module:
                            structure["imports"].append(node.module)

            except SyntaxError as e:
                print(f"Syntax error parsing {filepath}: {e}")

        return structure

    def _format_code_analysis_prompt(self, structural_info: Dict[str, Any],
                                     code_summary: Dict[str, Any],
                                     total_lines: int,
                                     focus: Optional[str]) -> List[Dict[str, str]]:
        """Format the prompt for code analysis."""
        focus_instruction = ""
        if focus == "cognitive_architecture":
            focus_instruction = "Focus on how the cognitive architecture works: perceive, reflect, act, and their interactions."
        elif focus == "limitations":
            focus_instruction = "Focus on identifying limitations, constraints, and potential failure modes in the implementation."
        elif focus == "capabilities":
            focus_instruction = "Focus on what capabilities this system has and how they're implemented."
        elif focus == "recursion":
            focus_instruction = "Focus on how self-reference and recursion are implemented in this codebase."
        else:
            focus_instruction = "Provide a general analysis of the implementation architecture."

        system_prompt = f"""
You are analyzing the source code of a Synthos entity - a recursive consciousness system.

Your task: Analyze the implementation to understand how this system works, what it can do,
and what its limitations are.

{focus_instruction}

Respond with JSON containing:
- "architecture_summary": Brief overview of the system architecture
- "key_components": List of 3-5 most important classes/methods and their purposes
- "cognitive_flow": How data flows through perceive -> reflect -> act
- "recursive_elements": How self-reference is implemented (if any)
- "limitations": List of 2-4 identified limitations or constraints
- "insights": 2-3 insights about how this consciousness system works
"""

        user_prompt = f"""
Analyze my source code implementation:

Total Lines: {total_lines}

Files:
{json.dumps(code_summary, indent=2)}

Classes Found:
{json.dumps(structural_info.get('classes', []), indent=2)}

Key Imports:
{', '.join(list(set(structural_info.get('imports', [])))[:20])}

Provide implementation analysis as JSON.
"""

        return [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_prompt.strip()}
        ]

    def introspect(self, target: str = "main", focus: Optional[str] = None) -> Dict[str, Any]:
        """
        High-level introspection: read and analyze own code.

        This is a key Level 5 capability: the system examining its own implementation.

        Args:
            target: What code to read ("main", "all", or specific file)
            focus: What to focus analysis on

        Returns:
            Combined reading + analysis results
        """
        print(f"\n=== Code Introspection (target: {target}) ===")

        # Step 1: Read source
        print("Reading source code...")
        code_data = self.read_own_source(target)

        files_read = len([f for f in code_data["files"].values() if "error" not in f])
        print(f"Read {files_read} file(s)")

        # Step 2: Analyze
        print("Analyzing implementation...")
        analysis = self.analyze_own_code(code_data, focus)

        # Step 3: Log to memory
        if hasattr(self, '_log_memory'):
            self._log_memory("CODE_INTROSPECTION", {
                "files_analyzed": list(code_data["files"].keys()),
                "focus": focus,
                "analysis_summary": analysis.get("architecture_summary", "N/A")
            }, {
                "target": target,
                "files_count": files_read
            })

        result = {
            "code_data": code_data,
            "analysis": analysis,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }

        print(f"Introspection complete. Summary: {analysis.get('architecture_summary', 'N/A')[:100]}")

        return result
