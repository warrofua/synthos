import streamlit as st
import os
import datetime
import pandas as pd # Add pandas import
import json         # Add json import
from simplesynthos import SimpleSynthos # Assuming simplesynthos.py is in the same directory

# --- Page Config ---
st.set_page_config(layout="wide", page_title="SimpleSynthos Interface")

# --- Helper Functions ---
def get_existing_memory_files(prefix="synthos_memory_"):
    """Finds existing synthos memory files."""
    try:
        files = [f for f in os.listdir('.') if f.startswith(prefix) and f.endswith('.json')]
        return files
    except FileNotFoundError:
        return []

def preprocess_log_for_display(log_entries: list, columns_to_stringify: list):
    """Converts specified columns in log entries to strings for st.dataframe."""
    if not log_entries:
        return pd.DataFrame() # Return empty DataFrame if no entries

    processed_entries = []
    # Ensure we handle potential reversal of lists passed in (like recent_entries)
    # Create DataFrame first, then apply string conversion for consistency
    temp_df = pd.DataFrame(log_entries)

    for col in columns_to_stringify:
        if col in temp_df.columns:
            # Apply conversion row by row to handle mixed types within the column robustly
            def stringify(x):
                if isinstance(x, (dict, list)):
                    try:
                        return json.dumps(x, indent=2) # Pretty print dicts/lists
                    except TypeError:
                        return str(x) # Fallback for non-serializable objects
                return str(x) # Convert everything else to string

            temp_df[col] = temp_df[col].apply(stringify)

    return temp_df

# --- Session State Initialization ---
if 'synthos_instance' not in st.session_state:
    st.session_state.synthos_instance = None
if 'last_action_result' not in st.session_state:
    st.session_state.last_action_result = None
if 'last_reflection_result' not in st.session_state:
    st.session_state.last_reflection_result = None

# --- Sidebar for Initialization/Loading and Status ---
st.sidebar.title("Synthos Control")

synthos = st.session_state.synthos_instance

if synthos is None:
    st.sidebar.subheader("Initialize New Synthos")
    # Simplified initialization - using a fixed prefix for now
    # In a real app, you might want more robust path handling/selection
    name = st.sidebar.text_input("Synthos Name", "MySynthos")
    initial_kernel = st.sidebar.text_area("Initial Kernel", "To learn and interact.")
    # Use a timestamp in the default prefix to avoid clashes during testing
    default_prefix = f"synthos_memory_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
    memory_prefix = st.sidebar.text_input("Memory File Prefix", default_prefix)
    llm_model = st.sidebar.text_input("LLM Model (e.g., qwen:7b)", "qwen:7b")
    llm_url = st.sidebar.text_input("LLM Base URL", "http://localhost:11434/v1")
    llm_key = st.sidebar.text_input("LLM API Key", "ollama", type="password")

    if st.sidebar.button("Initialize Synthos"):
        if name and initial_kernel and memory_prefix and llm_model and llm_url:
            try:
                st.session_state.synthos_instance = SimpleSynthos(
                    name=name,
                    initial_kernel=initial_kernel,
                    memory_path_prefix=memory_prefix,
                    llm_model_name=llm_model,
                    llm_base_url=llm_url,
                    llm_api_key=llm_key
                )
                st.sidebar.success(f"Synthos '{name}' initialized!")
                st.rerun() # Rerun to update the main page view
            except Exception as e:
                st.sidebar.error(f"Initialization failed: {e}")
        else:
            st.sidebar.warning("Please fill in all fields.")

    # --- Simple Loading (Placeholder) ---
    # st.sidebar.subheader("Load Existing Synthos")
    # existing_files = get_existing_memory_files()
    # selected_file = st.sidebar.selectbox("Select Memory File", existing_files, index=None, placeholder="Choose a file to load")
    # llm_model_load = st.sidebar.text_input("LLM Model (confirm)", "qwen:7b", key="load_model")
    # llm_url_load = st.sidebar.text_input("LLM Base URL (confirm)", "http://localhost:11434/v1", key="load_url")
    # llm_key_load = st.sidebar.text_input("LLM API Key (confirm)", "ollama", type="password", key="load_key")

    # if st.sidebar.button("Load Synthos") and selected_file:
    #      # Loading logic needs refinement. SimpleSynthos loads based on prefix+id.
    #      # Need to extract ID from filename or modify SimpleSynthos loading.
    #      st.sidebar.warning("Loading specific files is not fully implemented yet.")
         # try:
         #     # Placeholder: This assumes the class can be instantiated and will load correctly
         #     # This needs a way to pass the *specific file* or ID to load,
         #     # potentially modifying SimpleSynthos.__init__ or adding a load_from_file class method.
         #     st.sidebar.info(f"Attempting load for {selected_file}...") # Simulate loading
         #     # st.session_state.synthos_instance = SimpleSynthos(...) # Actual loading call
         #     # st.sidebar.success("Synthos loaded!")
         #     # st.rerun()
         # except Exception as e:
         #     st.sidebar.error(f"Loading failed: {e}")

else:
    # --- Display Synthos Status if Initialized ---
    st.sidebar.success(f"Synthos '{synthos.name}' Active")
    st.sidebar.markdown(f"**ID:** `{synthos.id}`")
    st.sidebar.markdown(f"**Epoch:** `{synthos.current_epoch}`")
    st.sidebar.markdown(f"**LLM:** `{synthos.llm_model_name}`")
    st.sidebar.markdown(f"**Memory File:** `{synthos.memory_path}`")
    st.sidebar.divider()
    st.sidebar.markdown("**Current Kernel:**")
    st.sidebar.info(synthos.get_current_kernel())
    st.sidebar.divider()
    if st.sidebar.button("Save State"):
        try:
            synthos.save_state()
            st.sidebar.success("State saved!")
        except Exception as e:
            st.sidebar.error(f"Save failed: {e}")


# --- Main Interaction Area ---
st.title("SimpleSynthos Interaction")

if synthos is None:
    st.warning("Please initialize or load a Synthos instance using the sidebar.")
else:
    tab1, tab2, tab3, tab4 = st.tabs(["Interact", "Kernel", "Memory", "Lifecycle"])

    with tab1:
        st.header("Perceive, Reflect, Act")

        # --- Perception ---
        st.subheader("Perceive Input")
        perception_source = st.text_input("Source", "USER_INPUT")
        perception_data = st.text_area("Data")
        if st.button("Perceive"):
            if perception_data:
                try:
                    with st.spinner("Perceiving and analyzing..."):
                        synthos.perceive(perception_source, perception_data, data_type="text")
                    st.success("Perception logged and analyzed (check Memory tab).")
                    # Optionally show the analysis result here if needed
                except Exception as e:
                    st.error(f"Perception failed: {e}")
            else:
                st.warning("Please enter data to perceive.")

        st.divider()

        # --- Reflection ---
        st.subheader("Trigger Reflection")
        reflection_prompt = st.text_input("Reflection Focus (Optional)", placeholder="e.g., Analyze coherence based on last interaction")
        if st.button("Reflect"):
            try:
                with st.spinner("Reflecting..."):
                    result = synthos.reflect(reflection_prompt or None) # Pass None if empty
                if result:
                    st.session_state.last_reflection_result = result
                    st.success("Reflection complete.")
                else:
                    st.warning("Reflection returned no result (check console/logs).")
                    st.session_state.last_reflection_result = "Reflection failed or produced no output."
            except Exception as e:
                st.error(f"Reflection failed: {e}")
                st.session_state.last_reflection_result = f"Error: {e}"

        if st.session_state.last_reflection_result:
            st.markdown("**Last Reflection Result:**")
            st.info(st.session_state.last_reflection_result)
            # Add a button to clear the result?
            # if st.button("Clear Reflection Result"):
            #     st.session_state.last_reflection_result = None
            #     st.rerun()


        st.divider()

        # --- Action ---
        st.subheader("Perform Action")
        action_task = st.text_area("Task Description")
        if st.button("Act"):
            if action_task:
                try:
                    with st.spinner("Attempting action..."):
                        result = synthos.act(action_task)
                    st.session_state.last_action_result = result
                    st.success("Action attempted.")
                except Exception as e:
                    st.error(f"Action failed: {e}")
                    st.session_state.last_action_result = {"status": "Failure", "result": f"Error: {e}"}
            else:
                st.warning("Please enter a task description.")

        if st.session_state.last_action_result:
            st.markdown("**Last Action Result:**")
            st.json(st.session_state.last_action_result) # Display the dict result nicely
            # Add a button to clear the result?
            # if st.button("Clear Action Result"):
            #     st.session_state.last_action_result = None
            #     st.rerun()

    with tab2:
        st.header("Kernel Management")
        st.subheader("Current Kernel")
        st.info(synthos.get_current_kernel())

        st.subheader("Edit Motivation (Kernel)")
        with st.form("kernel_edit_form"):
            new_kernel = st.text_area("New Kernel")
            reason = st.text_input("Reason for Change")
            submitted = st.form_submit_button("Update Kernel")
            if submitted:
                if new_kernel and reason:
                    try:
                        synthos.edit_motivation(new_kernel, reason)
                        st.success("Kernel updated successfully!")
                        # Consider saving state automatically here?
                        # synthos.save_state()
                        # st.toast("State saved automatically.")
                        st.rerun() # Rerun to show updated kernel immediately
                    except Exception as e:
                        st.error(f"Failed to update kernel: {e}")
                else:
                    st.warning("Please provide both a new kernel and a reason.")

        st.subheader("Kernel History")
        # Preprocess before displaying
        kernel_df = preprocess_log_for_display(synthos.kernel_log, ['kernel', 'reason', 'metadata']) # Added metadata just in case
        st.dataframe(kernel_df, use_container_width=True)

    with tab3:
        st.header("Memory Stream")
        st.metric("Total Memory Entries", len(synthos.memory_stream))
        
        st.subheader("Recent Entries")
        # Show last N entries, newest first
        num_entries = st.slider("Number of recent entries to show", 5, 100, 20)
        if synthos.memory_stream:
            # Make a copy to reverse without modifying original
            recent_entries = synthos.memory_stream[-num_entries:]
            # Preprocess before displaying
            recent_df = preprocess_log_for_display(recent_entries[::-1], ['content', 'metadata'])
            st.dataframe(recent_df, use_container_width=True) # Show newest first
        else:
            st.info("Memory stream is empty.")

        # Expander for full memory stream (might be slow for large streams)
        with st.expander("Show Full Memory Stream (potentially large)"):
            # Preprocess before displaying
            full_memory_df = preprocess_log_for_display(synthos.memory_stream, ['content', 'metadata'])
            st.dataframe(full_memory_df, use_container_width=True)


    with tab4:
        st.header("Epochs & Lifecycle")

        st.subheader("Epochs")
        st.metric("Current Epoch", synthos.current_epoch)
        if st.button("Advance to Next Epoch"):
             try:
                 synthos.advance_epoch()
                 st.success(f"Advanced to Epoch {synthos.current_epoch}")
                 # Consider saving state
                 # synthos.save_state()
                 st.rerun()
             except Exception as e:
                 st.error(f"Failed to advance epoch: {e}")

        st.subheader("Epoch Index")
        # Prepare data for better display (convert keys back to int if needed, though should be handled in class)
        epoch_data = {str(k): v for k, v in synthos.epoch_index.items()}
        st.json(epoch_data) # Simple JSON display for now

        # Placeholder for Summarization - just shows current summary
        st.subheader("Summarize Epoch")
        epoch_to_summarize = st.number_input("Epoch Number to Summarize", min_value=1, max_value=synthos.current_epoch, value=synthos.current_epoch, step=1)
        if st.button("Get Epoch Summary"):
            summary = synthos.summarize_epoch(epoch_to_summarize)
            if summary:
                st.write(f"**Summary for Epoch {epoch_to_summarize}:**")
                st.info(summary)
            else:
                st.warning(f"Could not retrieve summary for Epoch {epoch_to_summarize}.")

        st.divider()
        st.subheader("Lifecycle Actions")

        # --- Forking ---
        st.write("**Fork Synthos**")
        fork_name = st.text_input("New Fork Name", f"{synthos.name} Fork")
        # memory_inheritance = st.selectbox("Memory Inheritance", ["none"], index=0) # Only 'none' supported
        if st.button("Fork"):
             if fork_name:
                 try:
                     with st.spinner(f"Forking into '{fork_name}'..."):
                         new_synthos_instance = synthos.fork(fork_name) # Inheritance is 'none' by default
                     if new_synthos_instance:
                         st.success(f"Fork successful! New Synthos '{new_synthos_instance.name}' created (ID: {new_synthos_instance.id}). Its state is saved to its own file.")
                         # Note: The UI currently only manages one instance. A forked instance isn't loaded here.
                     else:
                         st.error("Forking failed (check console).")
                 except Exception as e:
                     st.error(f"Forking failed: {e}")
             else:
                 st.warning("Please provide a name for the fork.")

        # --- Archiving ---
        st.write("**Archive This Synthos**")
        archive_reason = st.text_input("Reason for Archiving")
        if st.button("Archive Synthos", type="primary"):
            if archive_reason:
                 try:
                     with st.spinner("Archiving..."):
                         synthos.archive(archive_reason)
                     st.success("Synthos archived successfully. State saved.")
                     st.warning("This instance is now archived. You may need to restart the app or load another instance.")
                     # We don't automatically clear the instance from session state here,
                     # but operations will be blocked by the _archived flag in the class.
                     st.rerun()
                 except Exception as e:
                     st.error(f"Archiving failed: {e}")
            else:
                 st.warning("Please provide a reason for archiving.")

# Add footer or credits if desired
# st.markdown("---")
# st.markdown("SimpleSynthos Streamlit UI") 