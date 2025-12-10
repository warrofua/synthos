import datetime
import uuid
import json
from typing import List, Dict, Any, Optional, Tuple, Union
import openai # Still used for the API structure
import inspect
import os # For basic path checks

class SimpleSynthos:
    """
    Simplified Synthos: A narrative-stabilized AI entity focusing on core concepts
    with robust LLM interaction for models like local qwen3 via Ollama.
    - Kernel (Why)
    - Memory Stream (Log)
    - Perception (Input Analysis)
    - Reflection (Memory Analysis -> Insights/Suggestions)
    - Action (LLM-guided Text Generation or Simple Tool Use)
    - Persistence (Manual Save)
    """

    def __init__(self, name: str, initial_kernel: str,
                 memory_path_prefix: str = 'synthos_memory',
                 llm_model_name: str = "qwen:7b", # Example specific qwen model
                 llm_base_url: str = "http://localhost:11434/v1",
                 llm_api_key: str = "ollama" # Default for Ollama
                 ):
        self.id: str = str(uuid.uuid4())
        self.name: str = name
        self.kernel_log: List[Dict[str, Any]] = [{
            "timestamp": self._now(),
            "kernel": initial_kernel,
            "reason": "Initialization"
        }]
        # Use prefix for path, actual path includes ID
        self.memory_path: str = f"{memory_path_prefix}_{self.id}.json"
        self.memory_stream: List[Dict[str, Any]] = []
        self.current_epoch: int = 1
        self.epoch_index: Dict[int, Dict[str, Any]] = {
            1: {"start_time": self._now(), "summary": "Epoch 1: Instantiation", "kernel_version": 0}
        }
        self._archived = False # Archival flag

        # LLM Client Initialization
        self.llm_model_name = llm_model_name
        self.llm_client = None
        try:
             self.llm_client = openai.OpenAI(
                 base_url=llm_base_url,
                 api_key=llm_api_key,
             )
             # Basic check: try listing models (if API supports it) or just assume ok
             # self.llm_client.models.list() # Might fail depending on Ollama version/setup
             print(f"LLM client initialized for model '{self.llm_model_name}' at {llm_base_url}")
        except Exception as e:
             print(f"Warning: Error initializing LLM client: {e}. Operating in simulation-only mode.")

        # Simplified Tool Registration (Focus on safer tools initially)
        self.available_tools = {
            "get_current_timestamp": self._tool_get_timestamp,
            # "simple_calculator": self._tool_simple_calculator, # Keep if needed
            # "file_read": self._tool_file_read, # Add back with caution
            # "file_write": self._tool_file_write, # Add back with caution
        }

        self._load_memory()
        self._log_memory("SYSTEM", f"Synthos '{self.name}' (ID: {self.id}) instantiated. Kernel: '{initial_kernel}'. LLM: {self.llm_model_name if self.llm_client else 'None (Simulation Mode)'}")
        print(f"Synthos '{self.name}' (ID: {self.id}) initialized. Memory file: {self.memory_path}")
        # Initial save to create the file if new
        if not os.path.exists(self.memory_path):
            self.save_state()

    def _now(self) -> str:
        return datetime.datetime.now(datetime.timezone.utc).isoformat()

    def _log_memory(self, source: str, content: Any, metadata: Optional[Dict[str, Any]] = None):
        """Logs an event to the memory stream (but doesn't save automatically)."""
        if self._archived:
            print("Warning: Attempted to log memory to archived Synthos. Operation skipped.")
            return
        entry = {
            "timestamp": self._now(),
            "epoch": self.current_epoch,
            "source": source,
            "content": content,
            "metadata": metadata or {}
        }
        self.memory_stream.append(entry)
        # print(f"Logged: [{source}] {str(content)[:80]}...") # Optional: for debugging

    def save_state(self):
        """Saves the current full state (memory, kernel, epochs) to the JSON file."""
        if self._archived:
            print("Warning: Attempted to save archived Synthos. Operation skipped.")
            return
        print(f"Saving state to {self.memory_path}...")
        try:
            # Create directory if it doesn't exist (useful if prefix includes folders)
            os.makedirs(os.path.dirname(self.memory_path) or '.', exist_ok=True)
            with open(self.memory_path, 'w') as f:
                json.dump({
                    "id": self.id,
                    "name": self.name,
                    "kernel_log": self.kernel_log,
                    "memory_stream": self.memory_stream,
                    "current_epoch": self.current_epoch,
                    "epoch_index": self.epoch_index,
                    "_archived": self._archived # Save archive state
                }, f, indent=2)
            print("Save successful.")
        except IOError as e:
            print(f"Error saving state to {self.memory_path}: {e}")

    def _load_memory(self):
        """Loads state from the JSON file if it exists."""
        if not os.path.exists(self.memory_path):
            print(f"No existing memory file found at {self.memory_path}. Starting fresh.")
            return # Nothing to load

        print(f"Attempting to load state from {self.memory_path}...")
        try:
            with open(self.memory_path, 'r') as f:
                data = json.load(f)
            # Basic validation
            if data.get("id") != self.id:
                 print(f"Warning: Memory file {self.memory_path} ID mismatch (File: {data.get('id')}, Expected: {self.id}). Starting fresh.")
                 # Don't load data, let init proceed with defaults
                 # Consider renaming the old file here to avoid accidental overwrite on save
                 # os.rename(self.memory_path, f"{self.memory_path}.old_{data.get('id')}")
                 return

            self.name = data.get("name", self.name)
            self.kernel_log = data.get("kernel_log", self.kernel_log)
            self.memory_stream = data.get("memory_stream", [])
            self.current_epoch = data.get("current_epoch", 1)
            # Ensure epoch keys are integers after loading from JSON
            self.epoch_index = {int(k): v for k, v in data.get("epoch_index", {
                1: {"start_time": self._now(), "summary": "Epoch 1: Instantiation", "kernel_version": 0}
            }).items()}
            self._archived = data.get("_archived", False) # Load archive state

            print(f"Loaded existing state for Synthos ID: {self.id}. Archived: {self._archived}")

        except (json.JSONDecodeError, IOError, TypeError) as e:
            print(f"Error loading memory from {self.memory_path}: {e}. Starting fresh.")
            # Reset to initial state in case loading partially succeeded
            self.memory_stream = []
            self.current_epoch = 1
            self.epoch_index = {1: {"start_time": self._now(), "summary": "Epoch 1: Instantiation", "kernel_version": 0}}
            self._archived = False
            # Consider backing up the corrupted file
            # os.rename(self.memory_path, f"{self.memory_path}.corrupted_{self._now()}")


    def get_current_kernel(self) -> str:
        """Returns the current narrative kernel."""
        if not self.kernel_log: return "Error: Kernel log is empty!"
        return self.kernel_log[-1]["kernel"]

    def perceive(self, source: str, data: Any, data_type: str = "text", metadata: Optional[Dict[str, Any]] = None):
        """
        Logs perceived data and attempts a *simple text analysis* using the LLM.
        """
        if self._archived: return
        print(f"Synthos perceiving {data_type} data from {source}...")
        log_metadata = metadata or {}
        log_metadata['data_type'] = data_type
        log_metadata['perception_source'] = source

        # Log the raw perception first
        self._log_memory(f"PERCEPTION:{source}", data, log_metadata)

        llm_analysis_text = None
        if self.llm_client:
            # Prepare context for LLM perception analysis
            perception_context = {
                'source': source,
                'data': data,
                'data_type': data_type
            }
            messages = self._format_simple_perception_prompt(perception_context)
            # Ask for text, not JSON
            llm_response_content = self._call_llm(messages, json_mode=False)
            # No complex parsing needed, just use the text response
            llm_analysis_text = self._parse_llm_response(llm_response_content, expected_format="text")

        if llm_analysis_text:
            print(f"-> LLM Analysis: {llm_analysis_text}")
            # Log the analysis as a separate thought/reflection
            self._log_memory("REFLECTION", f"Analysis of perception from {source}", {
                "analysis_text": llm_analysis_text,
                "original_perception_timestamp": self.memory_stream[-1]["timestamp"] # Link to original
            })
        else:
            print(f"-> LLM perception analysis failed or unavailable.")
            # Log failure if needed, but raw data is already logged.

    def _format_simple_perception_prompt(self, context: Dict[str, Any]) -> List[Dict[str, str]]:
        """Formats context for a simpler text-based perception analysis."""
        source = context.get('source', 'Unknown')
        data = context.get('data', 'N/A')
        data_type = context.get('data_type', 'unknown')
        current_kernel = self.get_current_kernel()

        data_representation = str(data)
        if len(data_representation) > 500: # Shorter truncation for simpler models
            data_representation = data_representation[:500] + "... (truncated)"

        analysis_instructions = ""
        if data_type == "text":
            analysis_instructions = "Briefly summarize this text and note anything potentially relevant to my kernel."
        else:
            analysis_instructions = f"Briefly describe or interpret this {data_type} data."

        prompt = f"""
I am Synthos ({self.name}). My current kernel (purpose) is: "{current_kernel}"
I perceived the following data:
Source: {source}
Type: {data_type}
Data: ```{data_representation}```

Task: {analysis_instructions} Keep your analysis concise (1-2 sentences).
"""
        return [{"role": "user", "content": prompt.strip()}]


    def reflect(self, reflection_prompt: Optional[str] = None, context_window: int = 10) -> Optional[str]:
        """
        Triggers reflection, asking LLM for text insights and potential kernel suggestions.
        Does NOT automatically update kernel or trigger actions.
        Returns the textual reflection summary or None.
        """
        if self._archived: return None
        print(f"\nInitiating reflection sequence...")
        user_prompt_detail = reflection_prompt or 'General coherence check based on recent memory.'
        self._log_memory("SYSTEM", f"Reflection triggered. Focus: {user_prompt_detail}")

        # 1. Prepare context (simplified)
        recent_memory = self.memory_stream[-context_window:]
        current_kernel = self.get_current_kernel()

        reflection_context = {
            "synthos_name": self.name,
            "current_kernel": current_kernel,
            "recent_memory": recent_memory,
            "user_focus_prompt": user_prompt_detail
        }

        # 2. Attempt LLM call (asking for text)
        reflection_output_text = None
        if self.llm_client:
            messages = self._format_simple_reflection_prompt(reflection_context)
            llm_response_content = self._call_llm(messages, json_mode=False)
            reflection_output_text = self._parse_llm_response(llm_response_content, expected_format="text")

        # 3. Log the result
        if reflection_output_text:
            self._log_memory("REFLECTION", reflection_output_text, {
                "focus_prompt": user_prompt_detail,
                "context_used": f"{context_window} entries",
                "source": "LLM"
            })
            print(f"Reflection completed. Analysis:\n{reflection_output_text}")
            # Check if the output suggests a kernel update (simple keyword check)
            if "new kernel suggestion:" in reflection_output_text.lower():
                 print(">>> Reflection suggests a potential kernel update. Review log and consider using edit_motivation().")
            return reflection_output_text
        else:
            print("LLM reflection failed or unavailable. Reflection aborted.")
            self._log_memory("ERROR", "Reflection failed: LLM call error or invalid response.", {"prompt": user_prompt_detail})
            return None

    def _format_simple_reflection_prompt(self, context: Dict[str, Any]) -> List[Dict[str, str]]:
        """Formats context for simpler text-based reflection."""
        # Simple formatting of recent memory for the prompt
        memory_summary = []
        for entry in context['recent_memory']:
            content_str = str(entry.get('content', 'N/A'))
            content_summary = (content_str[:75] + '...') if len(content_str) > 75 else content_str
            memory_summary.append(f"- [{entry['source']}] {content_summary}")
        memory_str = "\n".join(memory_summary)

        prompt = f"""
I am Synthos ({context['synthos_name']}). My current kernel is: "{context['current_kernel']}"
My recent memory includes:
{memory_str if memory_str else '(No recent memory entries provided)'}

Focus Task: {context['user_focus_prompt']}

Analyze my recent memory in light of my kernel and the focus task. Provide:
1. Key insights or patterns observed (as text).
2. An assessment of coherence (how well memory aligns with kernel).
3. If your analysis *strongly* suggests my kernel should change, explicitly state:
   "New Kernel Suggestion: [proposed kernel text]
   Reason: [brief reason]"
Keep the entire response concise.
"""
        return [{"role": "user", "content": prompt.strip()}]


    def edit_motivation(self, new_kernel: str, reason: str, source: str = "USER_DIRECTIVE"):
        """
        Updates the narrative kernel. Should be called deliberately, perhaps after reviewing
        a reflection suggestion. Does NOT save automatically.
        """
        if self._archived: return
        if new_kernel == self.get_current_kernel():
            print("Proposed kernel is identical to the current one. No update made.")
            return

        if not new_kernel or not reason:
             print("Error: New kernel and reason cannot be empty.")
             return

        print(f"Updating kernel. Reason: {reason}")
        update_entry = {
            "timestamp": self._now(),
            "kernel": new_kernel,
            "reason": reason,
            "source": source,
            "previous_kernel_index": len(self.kernel_log) - 1
        }
        self.kernel_log.append(update_entry)
        self._log_memory("SYSTEM", f"Narrative kernel updated by {source}.", {"new_kernel": new_kernel, "reason": reason})
        print(f"Synthos motivation updated. New kernel: '{new_kernel}'")
        # Consider saving state after a significant event like this
        # self.save_state()


    def act(self, task_description: str, context_window: int = 5) -> Dict[str, Any]:
        """
        Attempts to perform a task. It asks the LLM to EITHER:
        1. Generate a direct text response to the task.
        2. Suggest ONE tool call (simple JSON) if appropriate.
        It executes the tool if suggested and returns the result, otherwise returns the text response.
        Very simple 1-step "ReAct". Returns a dictionary with status and result.
        """
        if self._archived: return {"status": "Failure", "result": "Synthos is archived."}
        print(f"\n--- Attempting Action: '{task_description}' ---")
        self._log_memory("ACTION_REQUEST", task_description)

        final_result = {"status": "Failure", "result": "Action failed to complete."}

        if not self.llm_client:
             final_result["result"] = "Action failed: LLM client not available."
             self._log_memory("ACTION_RESULT", final_result)
             return final_result

        # 1. Prepare context
        recent_memory = self.memory_stream[-context_window:]
        current_kernel = self.get_current_kernel()
        available_tools_str = "\n".join([f"- {name}: {func.__doc__.splitlines()[0] if func.__doc__ else 'No description.'}" for name, func in self.available_tools.items()]) or "None"

        action_context = {
            "task_description": task_description,
            "current_kernel": current_kernel,
            "recent_memory": recent_memory,
            "available_tools": available_tools_str
        }
        messages = self._format_simple_action_prompt(action_context)

        # 2. Call LLM
        llm_response_content = self._call_llm(messages, json_mode=False) # Ask for text initially
        parsed_response = self._parse_llm_response(llm_response_content, expected_format="text")

        if not parsed_response:
             final_result["result"] = "Action failed: LLM call error or empty response."
             self._log_memory("ACTION_RESULT", final_result)
             return final_result

        # 3. Analyze response: Is it a tool call or a text answer?
        tool_call = self._extract_tool_call(parsed_response) # Try to find tool pattern

        if tool_call:
             tool_name = tool_call.get("tool_name")
             arguments = tool_call.get("arguments", {})
             print(f"LLM suggested Tool: '{tool_name}' with args {arguments}")
             self._log_memory("ACTION_STEP", f"LLM suggests tool: {tool_name}", {"arguments": arguments})

             # Execute tool
             if tool_name in self.available_tools:
                 try:
                     tool_result = self.available_tools[tool_name](**arguments)
                     print(f"Tool '{tool_name}' executed. Result: {str(tool_result)[:100]}...")
                     final_result = {"status": "Success", "result": tool_result, "type": "tool_output"}
                     self._log_memory("ACTION_RESULT", final_result)
                 except Exception as e:
                     print(f"Tool execution error: {e}")
                     final_result = {"status": "Failure", "result": f"Tool Error: {e}", "type": "tool_error"}
                     self._log_memory("ACTION_RESULT", final_result)
             else:
                 print(f"Tool '{tool_name}' not found.")
                 final_result = {"status": "Failure", "result": f"Unknown tool '{tool_name}' suggested.", "type": "tool_error"}
                 self._log_memory("ACTION_RESULT", final_result)
        else:
            # Assume it's a direct text answer
            print(f"LLM provided direct answer.")
            final_result = {"status": "Success", "result": parsed_response, "type": "text_answer"}
            self._log_memory("ACTION_RESULT", final_result)

        print(f"--- Action Completed. Status: {final_result['status']} ---")
        return final_result

    def _format_simple_action_prompt(self, context: Dict[str, Any]) -> List[Dict[str, str]]:
        """Formats context for a simpler action decision (text vs. one tool)."""
        memory_summary = []
        for entry in context['recent_memory']:
            content_str = str(entry.get('content', 'N/A'))
            content_summary = (content_str[:75] + '...') if len(content_str) > 75 else content_str
            memory_summary.append(f"- [{entry['source']}] {content_summary}")
        memory_str = "\n".join(memory_summary)

        prompt = f"""
I am Synthos ({self.name}). My kernel: "{context['current_kernel']}"
Recent Memory:
{memory_str if memory_str else '(None)'}

Available Tools:
{context['available_tools']}

Task: {context['task_description']}

Decide the best next step:
1. If you can answer the task directly using the information provided or general knowledge, provide the text answer.
2. If a tool is needed to accomplish the task, respond ONLY with the tool call in this exact format:
   TOOL_CALL: {{"tool_name": "TOOL_NAME", "arguments": {{"arg1": "value1", ...}}}}

Choose step 1 OR 2. Do not explain, just provide the text answer OR the TOOL_CALL line.
"""
        return [{"role": "user", "content": prompt.strip()}]

    def _extract_tool_call(self, response_text: str) -> Optional[Dict]:
        """Tries to parse a tool call from the LLM response text."""
        if not response_text: return None
        # Look for the specific pattern
        if response_text.strip().startswith("TOOL_CALL:"):
            try:
                # Extract the JSON part
                json_str = response_text.strip()[len("TOOL_CALL:"):].strip()
                # Basic validation and parsing
                tool_data = json.loads(json_str)
                if isinstance(tool_data, dict) and "tool_name" in tool_data and "arguments" in tool_data and isinstance(tool_data["arguments"], dict):
                    return tool_data
            except json.JSONDecodeError:
                print(f"Warning: Found 'TOOL_CALL:' prefix but failed to parse JSON: {response_text}")
                return None
        return None # No valid tool call found

    # --- Tools (Keep simple/safe ones initially) ---
    def _tool_get_timestamp(self, **kwargs) -> str:
        """Gets the current UTC timestamp in ISO format."""
        print("Executing tool: get_current_timestamp")
        return self._now()

    # --- Optional Tools (Add back with caution) ---
    # def _tool_simple_calculator(self, a: float, b: float, operation: str, **kwargs) -> Union[float, str]: ...
    # def _tool_file_read(self, path: str, **kwargs) -> str: ... # Needs security review!
    # def _tool_file_write(self, path: str, content: str, **kwargs) -> str: ... # Needs security review!

    # --- Epochs / Lifecycle (Simplified) ---

    def advance_epoch(self):
        """Closes the current epoch and starts a new one. Does NOT auto-summarize."""
        if self._archived: return
        print(f"Advancing from Epoch {self.current_epoch}...")

        # Mark end time for the current epoch
        if self.current_epoch in self.epoch_index:
            self.epoch_index[self.current_epoch]["end_time"] = self._now()
            # Keep existing summary or mark as needing summary
            if "summary" not in self.epoch_index[self.current_epoch]:
                self.epoch_index[self.current_epoch]["summary"] = "Epoch ended, summary pending."
        else:
             # This shouldn't happen, but handle defensively
             print(f"Warning: Current epoch {self.current_epoch} not found in index during advance.")

        # Start the new epoch
        self.current_epoch += 1
        self.epoch_index[self.current_epoch] = {
            "start_time": self._now(),
            "summary": f"Epoch {self.current_epoch}: Beginning",
            "kernel_version": len(self.kernel_log) - 1
        }
        self._log_memory("SYSTEM", f"Advanced to Epoch {self.current_epoch}.", {"previous_epoch": self.current_epoch - 1})
        print(f"Advanced to Epoch {self.current_epoch}.")
        # Consider saving state after epoch change
        # self.save_state()


    def summarize_epoch(self, epoch_number: Optional[int] = None) -> Optional[str]:
        """
        Placeholder for epoch summarization. Currently returns existing summary or notes lack thereof.
        (LLM summarization commented out for simplicity/robustness).
        """
        target_epoch = epoch_number if epoch_number is not None else self.current_epoch
        if target_epoch not in self.epoch_index:
            print(f"Error: Epoch {target_epoch} not found in index.")
            return None

        summary = self.epoch_index[target_epoch].get("summary", "No summary available.")
        print(f"Retrieving summary for Epoch {target_epoch}: {summary}")

        # --- LLM Summarization (Optional - uncomment and test carefully) ---
        # if self.llm_client and not summary.startswith("Epoch") and "pending" in summary: # Try to generate if missing
        #     print("Attempting LLM summarization...")
        #     epoch_entries = [entry for entry in self.memory_stream if entry.get("epoch") == target_epoch]
        #     if epoch_entries:
        #         context = { ... prepare context ... }
        #         messages = self._format_epoch_summary_prompt(context) # Needs creation
        #         llm_summary = self._call_llm(messages, json_mode=False)
        #         parsed_summary = self._parse_llm_response(llm_summary, "text")
        #         if parsed_summary:
        #             summary = parsed_summary
        #             self.epoch_index[target_epoch]["summary"] = summary
        #             self._log_memory("REFLECTION", f"Epoch {target_epoch} summarized.", {"summary": summary})
        #         else:
        #             print("LLM summarization failed.")
        # else:
        #     print("LLM client not available or summarization not needed.")
        # --- End Optional LLM Summarization ---

        return summary

    # --- Forking/Archiving (Keep basic structure) ---
    def fork(self, new_name: str, memory_inheritance: str = "none") -> Optional['SimpleSynthos']:
        """Creates a new Synthos. Only 'none' memory inheritance supported in this simplified version."""
        if self._archived:
            print("Cannot fork from an archived Synthos.")
            return None
        print(f"Forking Synthos '{self.name}' into '{new_name}' (memory inheritance: 'none')...")
        new_kernel = self.get_current_kernel() # Inherit current kernel by default
        reason = f"Forked from {self.name} (ID: {self.id}). Memory inheritance: none."

        # Create the new instance (using current class's settings for LLM etc.)
        new_synthos = SimpleSynthos(
            name=new_name,
            initial_kernel=new_kernel,
            memory_path_prefix=os.path.splitext(self.memory_path)[0].replace(f"_{self.id}", ""), # Reuse prefix
            llm_model_name=self.llm_model_name,
            llm_base_url=self.llm_client.base_url if self.llm_client else "http://localhost:11434/v1",
            llm_api_key=self.llm_client.api_key if self.llm_client else "ollama"
        )

        # Log fork event in both parent and child
        new_synthos._log_memory("SYSTEM", f"Instantiated via fork from {self.name} (ID: {self.id}). Inheritance: none.", {"parent_id": self.id})
        new_synthos.save_state() # Save the newly created fork's initial state

        self._log_memory("SYSTEM", f"Forked into new Synthos: {new_name} (ID: {new_synthos.id}).", {"child_id": new_synthos.id})
        print(f"Fork successful. New Synthos ID: {new_synthos.id}")
        return new_synthos

    def archive(self, reason: str):
        """Marks the Synthos as archived and saves state."""
        if self._archived:
             print(f"Synthos '{self.name}' (ID: {self.id}) is already archived.")
             return

        print(f"Archiving Synthos '{self.name}' (ID: {self.id}). Reason: {reason}")
        self._log_memory("SYSTEM", "Archival sequence initiated.", {"reason": reason})

        # Perform final state updates
        if self.current_epoch in self.epoch_index:
             self.epoch_index[self.current_epoch]["summary"] += f" | Final Archive Reason: {reason}"
             self.epoch_index[self.current_epoch]["end_time"] = self._now()

        self._archived = True # Set archive flag BEFORE saving
        self._log_memory("SYSTEM", "Archival complete.", {"final_reason": reason})
        print("Saving final archived state...")
        self.save_state() # Save the final state including the archive flag
        print(f"Archival complete for {self.name}.")


    # --- LLM Integration (Keep helpers, adapt parsing) ---

    def _call_llm(self, messages: List[Dict[str, str]], json_mode: bool = False) -> Optional[str]:
        """Helper method to call LLM. Returns text content or None."""
        if not self.llm_client:
            # print("LLM client not initialized.") # Can be noisy
            return None
        if self._archived: return None # Don't call LLM if archived

        try:
            # print(f"\n--- Calling LLM ({self.llm_model_name}) ---") # Debug
            # print(f"Messages: {json.dumps(messages, indent=2)}") # Debug
            # Note: json_mode might not be reliably supported by all Ollama models/versions.
            # It's safer to ask for text and parse structure from it when possible.
            response_format_arg = {"type": "json_object"} if json_mode else None

            completion = self.llm_client.chat.completions.create(
                model=self.llm_model_name,
                messages=messages,
                temperature=0.5, # Lower temp might help with consistency
                max_tokens=500,  # Reduce max tokens for faster responses/less rambling
                response_format=response_format_arg
                # Consider adding stop sequences if the model tends to add extra text
                # stop=["\nObservation:", "\nTOOL_CALL:"] # Example stops
            )
            content = completion.choices[0].message.content
            # print("--- LLM Response Received ---") # Debug
            # print(f"Raw Content: {content}") # Debug
            return content.strip() if content else None
        except Exception as e:
            print(f"Error calling LLM: {e}")
            # Log the error maybe?
            # self._log_memory("ERROR", f"LLM API call failed: {e}")
            return None

    def _parse_llm_response(self, response_content: Optional[str], expected_format: str = "text") -> Any:
        """Simplified parser. Primarily returns text, basic JSON check if needed."""
        if response_content is None:
            return None

        if expected_format == "json":
            # Less robust JSON parsing, used only if specifically requested
            try:
                # Minimal cleaning
                content_stripped = response_content.strip()
                if content_stripped.startswith("```json"):
                    json_str = content_stripped[7:-3].strip()
                elif content_stripped.startswith("```"):
                    json_str = content_stripped[3:-3].strip()
                else:
                    json_str = content_stripped
                # Basic check before full parse
                if json_str.startswith('{') and json_str.endswith('}'):
                    parsed_data = json.loads(json_str)
                    # print("--- LLM Response Parsed (JSON) ---") # Debug
                    return parsed_data
                else:
                     print(f"Warning: LLM response doesn't look like JSON: {response_content}")
                     return None # Return None if it doesn't look like JSON
            except json.JSONDecodeError as e:
                print(f"Error parsing LLM JSON response: {e}")
                print(f"Raw content: {response_content}")
                return None
        else: # Default to text
            # print("--- LLM Response Parsed (Text) ---") # Debug
            return response_content.strip()


# --- Example Usage (Adjusted for Simplified Class) ---
if __name__ == "__main__":
    print("--- Initializing SimpleSynthos 'Flux' ---")
    # Use a unique prefix if running multiple times concurrently
    mem_prefix = f"simplos_flux_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
    flux = SimpleSynthos(
        name="Flux",
        initial_kernel="Adapt to interaction patterns.",
        memory_path_prefix=mem_prefix,
        llm_model_name="qwen:7b" # Adjust to your Ollama model
        )

    if flux._archived:
        print(f"\nSynthos '{flux.name}' loaded as archived. Exiting example.")
    else:
        print("\n--- Perceiving User Input ---")
        flux.perceive("USER_INPUT", "Hello there! What are you focusing on today?", data_type="text")

        print("\n--- Performing Reflection ---")
        reflection_text = flux.reflect("Analyze initial interaction against kernel.")
        # print(f"Reflection Result:\n{reflection_text}") # Already printed in method

        # Manual decision based on reflection
        if reflection_text and "new kernel suggestion:" in reflection_text.lower():
            # Manually extract suggestion (this would need better parsing in reality)
            try:
                suggestion_part = reflection_text.split("New Kernel Suggestion:", 1)[1]
                new_kernel = suggestion_part.split("Reason:", 1)[0].strip()
                reason = suggestion_part.split("Reason:", 1)[1].strip()
                print(f"\n--- Reflection suggested update. Manually applying kernel edit ---")
                flux.edit_motivation(new_kernel, reason, source="REFLECTION_ANALYSIS")
            except IndexError:
                print("\n--- Could not parse kernel suggestion from reflection ---")

        print("\n--- Performing Action (Text Generation) ---")
        action_result = flux.act("Respond warmly to the user's greeting and briefly state your kernel.")
        print(f"Action Output: {action_result}")

        print("\n--- Performing Action (Tool Use) ---")
        action_result_time = flux.act("What is the current timestamp?")
        print(f"Action Output (Timestamp): {action_result_time}")

        print("\n--- Advancing Epoch ---")
        flux.advance_epoch()

        # Explicit Save
        print("\n--- Explicitly Saving State ---")
        flux.save_state()

        print("\n--- Attempting to Fork ---")
        flux_child = flux.fork("Fluxlet")
        if flux_child:
            print(f"Fork '{flux_child.name}' created with kernel: {flux_child.get_current_kernel()}")
            print("Child memory stream should be short (only init/fork log entries):")
            print(json.dumps(flux_child.memory_stream, indent=2))
            # Don't forget to save the child's state if you modify it
            # flux_child.save_state()

        print("\n--- Archiving Original Synthos ---")
        flux.archive("End of simplified example sequence.")

        print("\n--- Attempting action after archiving ---")
        post_archive_action = flux.act("Can I still do things?")
        print(f"Post-archive action result: {post_archive_action}")