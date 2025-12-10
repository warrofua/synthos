import streamlit as st
from synthos import Synthos # Assuming synthos.py is in the same directory
import datetime
import os

# --- Page Configuration ---
st.set_page_config(layout="wide", page_title="Synthos UI")
st.title("🧠 Synthos Interaction UI")

# --- Helper Functions ---
def get_synthos_instance():
    """Retrieves the Synthos instance from session state."""
    return st.session_state.get('synthos_instance', None)

def display_memory(synthos_instance, num_entries=20):
    """Displays the last N memory entries."""
    if synthos_instance:
        st.subheader("Memory Stream (Recent Entries)")
        memory = synthos_instance.get_full_history()
        if memory:
            # Display in reverse chronological order
            with st.container(height=400):
                for entry in reversed(memory[-num_entries:]):
                    timestamp = entry.get('timestamp', 'N/A').split('T')[1].split('.')[0] # Just time
                    source = entry.get('source', 'Unknown')
                    content_str = str(entry.get('content', 'N/A'))
                    metadata_str = str(entry.get('metadata', '{}'))

                    # Use columns for better layout
                    col1, col2 = st.columns([1, 5])
                    with col1:
                        st.caption(f"{timestamp} [{source}]")
                    with col2:
                        st.markdown(f"**Content:** `{content_str[:150]}{'...' if len(content_str) > 150 else ''}`")
                        if metadata_str != '{}':
                             st.caption(f"Metadata: `{metadata_str[:100]}{'...' if len(metadata_str) > 100 else ''}`")
                    st.divider()
        else:
            st.caption("Memory stream is empty.")

# --- Initialization and Sidebar --- #

synthos = get_synthos_instance()

with st.sidebar:
    st.header("Synthos Control")
    if synthos:
        st.success(f"Instance '{synthos.name}' loaded (ID: ...{synthos.id[-6:]})")
        st.caption(f"Kernel: {synthos.get_current_kernel()}")
        if st.button("🗑️ Delete Instance & Memory"):
            try:
                os.remove(synthos.memory_path)
                st.success(f"Deleted memory file: {synthos.memory_path}")
            except FileNotFoundError:
                st.warning(f"Memory file not found: {synthos.memory_path}")
            except Exception as e:
                st.error(f"Error deleting memory file: {e}")
            # Clear from session state
            del st.session_state['synthos_instance']
            st.rerun()

    else:
        st.info("No Synthos instance loaded.")
        st.subheader("Create New Instance")
        # Default unique name suggestion
        default_name = f"Synthos_{datetime.datetime.now().strftime('%H%M%S')}"
        name = st.text_input("Name", value=default_name)
        kernel = st.text_area("Initial Kernel", value="Observe, Orient, Decide, Act.", height=100)
        # Add LLM Config options (optional, could be advanced settings)
        # llm_model = st.text_input("LLM Model", value="qwen3")
        # llm_url = st.text_input("LLM URL", value="http://localhost:11434/v1")

        if st.button("✨ Create Synthos"):
            if name and kernel:
                with st.spinner("Initializing Synthos... This may take a moment."):
                    try:
                        # Basic init for now, assuming defaults for LLM
                        new_synthos = Synthos(name=name, initial_kernel=kernel)
                        st.session_state['synthos_instance'] = new_synthos
                        st.success(f"Synthos '{name}' created!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to create Synthos: {e}")
            else:
                st.warning("Please provide a name and initial kernel.")

# --- Main Interaction Area --- #

if synthos:
    col_perceive, col_act = st.columns(2)

    with col_perceive:
        st.subheader("Perception Input")
        perception_source = st.text_input("Source", value="USER_UI", key="p_source")
        perception_data = st.text_area("Data (Text)", height=100, key="p_data")
        if st.button("👁️ Perceive", key="b_perceive"):
            if perception_data:
                with st.spinner("Synthos is perceiving..."):
                    synthos.perceive(source=perception_source, data=perception_data, data_type="text")
                st.toast("Perception logged.")
                # No rerun needed, memory display updates automatically
            else:
                st.warning("Please enter data to perceive.")

    with col_act:
        st.subheader("Action Task")
        action_task = st.text_area("Task Description", height=100, key="a_task")
        if st.button("🚀 Act", key="b_act"):
            if action_task:
                with st.spinner("Synthos is acting (ReAct loop)... This might take several steps."):
                    result = synthos.act(task_description=action_task)
                st.toast(f"Action finished. Status: {result.get('status')}")
                if result.get('details'):
                     st.success(f"Final Answer/Details: {result['details']}")
                if result.get('status') == 'Failure' and result.get('details'):
                     st.warning(f"Failure Reason: {result['details']}")
                # Rerun to update memory display fully after action
                st.rerun()
            else:
                st.warning("Please enter a task description.")

    st.divider()

    # Display Memory
    display_memory(synthos)

else:
    st.warning("Please create a Synthos instance using the sidebar to begin.") 