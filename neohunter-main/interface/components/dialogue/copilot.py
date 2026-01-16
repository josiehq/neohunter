"""
NeoHunter Co-Pilot Panel
Right sidebar chat interface with context-aware suggestions and tutorials
"""

import streamlit as st
from datetime import datetime
from typing import Dict, List, Any
from core.state import create_slo, save_session_template, load_session_template
from core.api import get_api_client
from core.theme import create_status_indicator

def render_copilot_panel():
    """Render the co-pilot chat panel with context-aware features"""
    
    # Panel header
    render_copilot_header()
    
    # Context-aware suggestions
    render_context_suggestions()
    
    # Chat interface
    render_copilot_chat()
    
    # Memory attachments
    render_memory_attachments()
    
    # Tutorial overlay
    render_tutorial_overlay()

def render_copilot_header():
    """Render co-pilot panel header"""
    
    st.markdown("""
    <div style="text-align: center; margin-bottom: 1rem;">
        <h4 style="color: var(--steel-light); margin-bottom: 0.5rem;">🤖 AI Co-Pilot</h4>
        <div style="height: 2px; background: linear-gradient(90deg, var(--indigo-primary), var(--steel-primary)); border-radius: 1px;"></div>
    </div>
    """, unsafe_allow_html=True)
    
    # Co-pilot status
    api_connected = st.session_state.get('api_connected', False)
    status_html = create_status_indicator("active" if api_connected else "idle", "small")
    
    st.markdown(f"""
    <div class="void-card" style="text-align: center; padding: 0.75rem; margin-bottom: 1rem;">
        {status_html}
        <div style="font-size: 0.75rem; color: var(--text-secondary); margin-top: 0.25rem;">
            {"Connected" if api_connected else "Offline"}
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_context_suggestions():
    """Render context-aware suggestions based on current state"""
    
    cognitive_mode = st.session_state.get('cognitive_mode', 'RECON')
    current_target = st.session_state.get('current_target')
    active_scans = st.session_state.get('active_scans', [])
    
    # Mode-specific suggestions
    suggestions = get_context_suggestions(cognitive_mode, current_target, active_scans)
    
    if suggestions:
        st.markdown("#### 💡 Suggestions")
        
        for i, suggestion in enumerate(suggestions):
            suggestion_id = f"suggestion_{i}"
            
            # Suggestion card
            st.markdown(f"""
            <div class="void-card" style="
                margin: 0.5rem 0; 
                padding: 0.75rem; 
                cursor: pointer; 
                transition: all 0.3s ease;
                border: 1px solid var(--border-color);
                border-radius: 8px;
            " onmouseover="
                this.style.borderColor='var(--steel-primary)';
                this.style.transform='translateY(-2px)';
            " onmouseout="
                this.style.borderColor='var(--border-color)';
                this.style.transform='translateY(0)';
            " onclick="applySuggestion('{suggestion['action']}')">
                <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
                    <span style="font-size: 1.25rem;">{suggestion['icon']}</span>
                    <div style="font-weight: 500; color: var(--text-primary);">{suggestion['title']}</div>
                </div>
                <div style="font-size: 0.875rem; color: var(--text-secondary);">{suggestion['description']}</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Action button
            if st.button(f"Apply: {suggestion['title']}", key=suggestion_id, use_container_width=True):
                apply_suggestion_action(suggestion)

def get_context_suggestions(cognitive_mode: str, current_target: str, active_scans: List) -> List[Dict[str, Any]]:
    """Get context-aware suggestions based on current state"""
    
    suggestions = []
    
    # Mode-based suggestions
    if cognitive_mode == "RECON":
        suggestions.extend([
            {
                "icon": "🔍",
                "title": "Start Reconnaissance",
                "description": "Begin systematic enumeration of target assets",
                "action": "start_recon"
            },
            {
                "icon": "🗺️",
                "title": "Asset Discovery",
                "description": "Map target infrastructure and services",
                "action": "asset_discovery"
            }
        ])
    
    elif cognitive_mode == "ANALYSIS":
        suggestions.extend([
            {
                "icon": "🧠",
                "title": "Vulnerability Analysis",
                "description": "Analyze discovered assets for security issues",
                "action": "vuln_analysis"
            },
            {
                "icon": "📊",
                "title": "Risk Assessment",
                "description": "Evaluate business impact of findings",
                "action": "risk_assessment"
            }
        ])
    
    elif cognitive_mode == "MUTATION":
        suggestions.extend([
            {
                "icon": "🔄",
                "title": "Input Fuzzing",
                "description": "Test application inputs with various payloads",
                "action": "fuzzing"
            },
            {
                "icon": "⚡",
                "title": "Logic Testing",
                "description": "Test application logic and workflows",
                "action": "logic_testing"
            }
        ])
    
    elif cognitive_mode == "EXPLOIT":
        suggestions.extend([
            {
                "icon": "💥",
                "title": "Exploit Development",
                "description": "Develop proof-of-concept exploits",
                "action": "exploit_dev"
            },
            {
                "icon": "🎯",
                "title": "Impact Demonstration",
                "description": "Demonstrate real-world impact of vulnerabilities",
                "action": "impact_demo"
            }
        ])
    
    # Context-specific suggestions
    if not active_scans and not current_target:
        suggestions.append({
            "icon": "🎯",
            "title": "New Target",
            "description": "Set up a new hunting session",
            "action": "new_target"
        })
    
    if active_scans:
        suggestions.append({
            "icon": "📈",
            "title": "Review Progress",
            "description": "Check current scan status and results",
            "action": "review_progress"
        })
    
    return suggestions[:3]  # Limit to 3 suggestions

def apply_suggestion_action(suggestion: Dict[str, Any]):
    """Apply a suggestion action"""
    
    action = suggestion.get('action', '')
    
    if action == "start_recon":
        st.session_state.cognitive_mode = "RECON"
        st.info("Starting reconnaissance mode...")
    
    elif action == "new_target":
        st.info("New target selection would open here")
    
    elif action == "review_progress":
        st.info("Review progress - switching to Quest Log")
        # Would switch to quest log tab
    
    else:
        st.info(f"Applying suggestion: {action}")
    
    # Create SLO entry
    create_slo(
        meta_type="SUGGESTION",
        node_type="ACTION",
        label=f"Applied Suggestion: {suggestion.get('title', 'Unknown')}",
        description=suggestion.get('description', '')
    )
    
    st.rerun()

def render_copilot_chat():
    """Render the co-pilot chat interface"""
    
    st.markdown("#### 💬 Quick Chat")
    
    # Chat container
    st.markdown("""
    <div class="void-card" style="
        background: var(--void-medium);
        border: 1px solid var(--border-color);
        border-radius: 8px;
        padding: 0.75rem;
        margin: 0.5rem 0;
        min-height: 200px;
        max-height: 300px;
        overflow-y: auto;
    ">
    """, unsafe_allow_html=True)
    
    # Quick chat input
    chat_input = st.text_input(
        "Ask the Co-Pilot",
        key="copilot_chat_input",
        placeholder="Quick question...",
        label_visibility="collapsed"
    )
    
    col1, col2 = st.columns(2, gap="small")
    
    with col1:
        if st.button("Send", key="copilot_send", use_container_width=True):
            if chat_input.strip():
                handle_copilot_chat(chat_input)
    
    with col2:
        if st.button("Clear", key="copilot_clear", use_container_width=True):
            clear_copilot_chat()
    
    # Quick question buttons
    st.markdown("#### ⚡ Quick Questions")
    
    quick_questions = [
        "What should I check next?",
        "Analyze current progress",
        "Suggest attack vectors",
        "Review security findings"
    ]
    
    for i, question in enumerate(quick_questions):
        if st.button(question, key=f"quick_q_{i}", use_container_width=True):
            handle_copilot_chat(question)
    
    st.markdown("</div>", unsafe_allow_html=True)

def handle_copilot_chat(message: str):
    """Handle co-pilot chat interaction"""
    
    if not message.strip():
        return
    
    # Get contextual response
    response = get_contextual_response(message)
    
    # Display response
    st.success(f"**Co-Pilot:** {response}")
    
    # Create SLO entry
    create_slo(
        meta_type="CHAT",
        node_type="ACTION",
        label="Co-Pilot Interaction",
        description=f"User asked: {message[:50]}..."
    )
    
    st.rerun()

def get_contextual_response(message: str) -> str:
    """Get contextual response from co-pilot"""
    
    cognitive_mode = st.session_state.get('cognitive_mode', 'RECON')
    active_scans = st.session_state.get('active_scans', [])
    
    message_lower = message.lower()
    
    if 'next' in message_lower or 'what should' in message_lower:
        if cognitive_mode == "RECON":
            return "Based on your current reconnaissance mode, I recommend scanning for subdomains and analyzing the technology stack. Would you like me to help set up automated discovery?"
        elif cognitive_mode == "ANALYSIS":
            return "In analysis mode, focus on identifying vulnerability patterns and assessing their potential impact. Check the Quest Log for detailed findings."
        elif cognitive_mode == "MUTATION":
            return "For mutation testing, try fuzzing input fields and testing edge cases. The Terminal tab has useful testing commands ready."
        else:
            return "In exploitation mode, prioritize high-impact vulnerabilities with reliable exploits. Document your proof-of-concepts carefully."
    
    elif 'progress' in message_lower or 'status' in message_lower:
        if active_scans:
            return f"You have {len(active_scans)} active scans running. Check the Quest Log tab for detailed progress and results."
        else:
            return "No active scans detected. Consider starting a new hunting session or loading a previous project."
    
    elif 'attack' in message_lower or 'vector' in message_lower:
        if cognitive_mode == "RECON":
            return "For reconnaissance, focus on subdomain enumeration, port scanning, and technology fingerprinting. Each discovery provides new attack vectors to explore."
        elif cognitive_mode == "ANALYSIS":
            return "Based on your analysis, prioritize vulnerabilities by CVSS score and business impact. Cross-reference with known exploit databases."
        else:
            return "Consider both technical exploits and social engineering vectors. Sometimes the human element provides the most interesting opportunities."
    
    else:
        return f"In {cognitive_mode} mode, I'm here to guide your security research. What specific aspect would you like me to help analyze?"

def clear_copilot_chat():
    """Clear co-pilot chat"""
    st.info("Co-Pilot chat cleared")
    st.rerun()

def render_memory_attachments():
    """Render NotebookLM-style memory attachments"""
    
    st.markdown("#### 🧠 Memory Attachments")
    
    active_memories = st.session_state.get('active_memories', [])
    
    if not active_memories:
        st.markdown("""
        <div class="void-card" style="text-align: center; padding: 1rem; margin: 0.5rem 0;">
            <div style="font-size: 1.5rem; margin-bottom: 0.5rem;">💾</div>
            <div style="font-size: 0.875rem; color: var(--text-secondary);">No memories attached</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Display active memories
        for i, memory in enumerate(active_memories):
            memory_name = memory.get('name', f"Memory {i+1}")
            loaded_at = memory.get('loaded_at', '')
            
            st.markdown(f"""
            <div class="void-card" style="margin: 0.5rem 0; padding: 0.75rem;">
                <div style="display: flex; align-items: center; justify-content: space-between;">
                    <div>
                        <div style="font-weight: 500; color: var(--text-primary);">{memory_name}</div>
                        <div style="font-size: 0.75rem; color: var(--text-secondary);">{loaded_at}</div>
                    </div>
                    <button onclick="removeMemory('{memory.get('template_id', '')}')" 
                            style="background: none; border: none; color: var(--accent-danger); cursor: pointer;">
                        🗑️
                    </button>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Memory controls
    col1, col2 = st.columns(2, gap="small")
    
    with col1:
        if st.button("💾 Save Memory", key="save_memory", use_container_width=True):
            save_current_memory()
    
    with col2:
        if st.button("📂 Load Memory", key="load_memory", use_container_width=True):
            load_saved_memory()

def save_current_memory():
    """Save current session as memory"""
    
    memory_name = st.text_input("Memory Name", key="memory_name_input")
    if memory_name:
        template_id = save_session_template(memory_name)
        st.success(f"Memory saved: {memory_name}")
        st.rerun()

def load_saved_memory():
    """Load a saved memory"""
    
    session_templates = st.session_state.get('session_templates', [])
    if not session_templates:
        st.info("No saved memories available")
        return
    
    template_options = {t.get('template_id', ''): t.get('name', 'Unnamed') for t in session_templates}
    selected_template = st.selectbox(
        "Select Memory",
        list(template_options.keys()),
        format_func=lambda x: template_options[x]
    )
    
    if st.button("Load Memory", key="confirm_load_memory"):
        if load_session_template(selected_template):
            st.success(f"Memory loaded: {template_options[selected_template]}")
            st.rerun()

def render_tutorial_overlay():
    """Render tutorial overlay for novice mode"""
    
    novice_mode = st.session_state.get('user_config', {}).get('novice_mode', False)
    
    if not novice_mode:
        return
    
    st.markdown("#### 📚 Tutorial Mode")
    
    # Tutorial content based on current cognitive mode
    cognitive_mode = st.session_state.get('cognitive_mode', 'RECON')
    
    tutorials = {
        "RECON": {
            "title": "🔍 Reconnaissance Basics",
            "steps": [
                "Start with passive reconnaissance using Google and social media",
                "Use tools like nmap, dirb, and nikto for active scanning",
                "Document all findings in the Quest Log",
                "Map the attack surface systematically"
            ]
        },
        "ANALYSIS": {
            "title": "🧠 Analysis Techniques",
            "steps": [
                "Categorize findings by severity and impact",
                "Cross-reference with vulnerability databases",
                "Assess business risk of each finding",
                "Prioritize based on exploitability"
            ]
        },
        "MUTATION": {
            "title": "🔄 Mutation Testing",
            "steps": [
                "Identify input fields and parameters",
                "Test with various payload types",
                "Look for unexpected behavior changes",
                "Document edge cases and anomalies"
            ]
        },
        "EXPLOIT": {
            "title": "💥 Exploitation Process",
            "steps": [
                "Develop proof-of-concept exploits",
                "Test in safe, controlled environments",
                "Document impact and remediation",
                "Report through proper channels"
            ]
        }
    }
    
    tutorial = tutorials.get(cognitive_mode, tutorials["RECON"])
    
    with st.expander(tutorial["title"], expanded=True):
        for i, step in enumerate(tutorial["steps"], 1):
            st.markdown(f"**{i}.** {step}")
    
    # Tutorial controls
    if st.button("Disable Tutorial Mode", key="disable_tutorial"):
        st.session_state.user_config['novice_mode'] = False
        st.rerun()

def get_copilot_statistics() -> Dict[str, Any]:
    """Get co-pilot usage statistics"""
    
    return {
        'suggestions_shown': 0,  # Would track this
        'chat_interactions': len(st.session_state.get('chat_history', [])),
        'memories_attached': len(st.session_state.get('active_memories', [])),
        'tutorial_mode': st.session_state.get('user_config', {}).get('novice_mode', False)
    }
