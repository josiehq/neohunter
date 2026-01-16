"""
NeoHunter Blank Chat Component
Distraction-free AI interaction with selected persona
"""

import streamlit as st
from datetime import datetime
from typing import Dict, List, Any
from core.state import create_slo
from core.api import get_api_client
from core.theme import create_status_indicator

def render_blank_chat():
    """Render the blank chat interface for distraction-free AI interaction"""
    
    # Blank chat header
    render_blank_chat_header()
    
    # Chat interface
    render_chat_interface()
    
    # Chat controls
    render_chat_controls()

def render_blank_chat_header():
    """Render blank chat header with persona info"""
    
    persona = st.session_state.get('persona', 'Roark')
    cognitive_mode = st.session_state.get('cognitive_mode', 'RECON')
    
    # Persona configurations
    personas = {
        "Roark": {
            "icon": "🏗️",
            "description": "Architectural Precision",
            "personality": "Uncompromising, precise, methodical",
            "expertise": "Systematic analysis, architectural patterns, security fundamentals"
        },
        "Josie": {
            "icon": "🖥️", 
            "description": "Hacker-Kinetic",
            "personality": "Agile, creative, resourceful",
            "expertise": "Creative exploitation, lateral thinking, innovative techniques"
        }
    }
    
    current_persona = personas.get(persona, personas["Roark"])
    
    col1, col2, col3 = st.columns([2, 1, 1], gap="medium")
    
    with col1:
        st.markdown("### 💬 Blank Chat")
        st.markdown("*Distraction-free AI interaction*")
        
        # Persona description
        st.markdown(f"""
        <div class="void-card" style="padding: 1rem; margin: 1rem 0;">
            <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
                <span style="font-size: 1.5rem;">{current_persona['icon']}</span>
                <div>
                    <div style="font-weight: bold; color: var(--text-primary);">{persona}</div>
                    <div style="font-size: 0.875rem; color: var(--text-secondary);">{current_persona['description']}</div>
                </div>
            </div>
            <div style="font-size: 0.875rem; color: var(--text-secondary); line-height: 1.4;">
                <strong>Personality:</strong> {current_persona['personality']}<br>
                <strong>Expertise:</strong> {current_persona['expertise']}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # Cognitive mode indicator
        mode_colors = {
            'RECON': 'safe',
            'ANALYSIS': 'active',
            'MUTATION': 'warning', 
            'EXPLOIT': 'danger'
        }
        mode_color = mode_colors.get(cognitive_mode, 'idle')
        status_html = create_status_indicator(mode_color, "small")
        
        st.markdown(f"""
        <div class="void-card" style="text-align: center; padding: 1rem;">
            <div style="font-size: 1.5rem; margin-bottom: 0.5rem;">🧠</div>
            {status_html}
            <div style="font-size: 0.75rem; color: var(--text-secondary); margin-top: 0.5rem;">Mode: {cognitive_mode}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        # Chat statistics
        chat_history = st.session_state.get('chat_history', [])
        message_count = len(chat_history)
        
        st.markdown(f"""
        <div class="void-card" style="text-align: center; padding: 1rem;">
            <div style="font-size: 1.5rem; margin-bottom: 0.5rem;">💬</div>
            <div style="font-size: 1.25rem; font-weight: bold; color: var(--steel-light);">{message_count}</div>
            <div style="font-size: 0.75rem; color: var(--text-secondary); margin-top: 0.5rem;">Messages</div>
        </div>
        """, unsafe_allow_html=True)

def render_chat_interface():
    """Render the main chat interface"""
    
    chat_history = st.session_state.get('chat_history', [])
    
    # Chat container
    st.markdown("""
    <div class="void-card" style="
        background: var(--void-black);
        border: 2px solid var(--steel-primary);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        min-height: 400px;
        max-height: 600px;
        overflow-y: auto;
    ">
    """, unsafe_allow_html=True)
    
    if not chat_history:
        # Welcome message
        render_welcome_message()
    else:
        # Render chat history
        for i, message in enumerate(chat_history):
            render_chat_message(message, i)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Chat input
    render_chat_input()

def render_welcome_message():
    """Render welcome message for blank chat"""
    
    persona = st.session_state.get('persona', 'Roark')
    cognitive_mode = st.session_state.get('cognitive_mode', 'RECON')
    
    welcome_messages = {
        "Roark": f"""
        <div style="margin: 1rem 0; padding: 1.5rem; background: var(--void-medium); border-radius: 8px; border-left: 4px solid var(--steel-primary);">
            <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem;">
                <span style="font-size: 1.5rem;">🏗️</span>
                <strong style="color: var(--steel-light);">Roark</strong>
                <span style="font-size: 0.75rem; color: var(--text-secondary);">• {cognitive_mode} Mode</span>
            </div>
            <div style="color: var(--text-primary); line-height: 1.6;">
                <p>Greetings. I am Roark, your architectural precision guide for systematic security analysis.</p>
                <p>I approach every problem with methodical rigor and uncompromising standards. Together, we will dissect complex security challenges with architectural clarity.</p>
                <p><em>Ask me about security patterns, systematic approaches, or architectural vulnerabilities. I will provide structured, methodical analysis.</em></p>
            </div>
        </div>
        """,
        "Josie": f"""
        <div style="margin: 1rem 0; padding: 1.5rem; background: var(--void-medium); border-radius: 8px; border-left: 4px solid var(--accent-success);">
            <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem;">
                <span style="font-size: 1.5rem;">🖥️</span>
                <strong style="color: var(--accent-success);">Josie</strong>
                <span style="font-size: 0.75rem; color: var(--text-secondary);">• {cognitive_mode} Mode</span>
            </div>
            <div style="color: var(--text-primary); line-height: 1.6;">
                <p>Hey there! I'm Josie, your hacker-kinetic partner in digital exploration.</p>
                <p>I love creative solutions, lateral thinking, and finding unconventional paths through security challenges. When the traditional approach hits a wall, that's when things get interesting!</p>
                <p><em>Ready to explore some creative attack vectors? Let's think outside the box and find those hidden vulnerabilities!</em></p>
            </div>
        </div>
        """
    }
    
    welcome_html = welcome_messages.get(persona, welcome_messages["Roark"])
    st.markdown(welcome_html, unsafe_allow_html=True)

def render_chat_message(message: Dict[str, Any], index: int):
    """Render individual chat message"""
    
    role = message.get('role', 'user')
    content = message.get('content', '')
    timestamp = message.get('timestamp', '')
    persona = st.session_state.get('persona', 'Roark')
    
    if role == 'user':
        # User message
        message_html = f"""
        <div style="margin: 1rem 0; text-align: right;">
            <div style="display: inline-block; max-width: 80%;">
                <div style="background: linear-gradient(135deg, var(--indigo-primary), var(--steel-primary)); color: white; padding: 1rem; border-radius: 12px 12px 4px 12px;">
                    <div style="font-size: 0.875rem; margin-bottom: 0.5rem; opacity: 0.8;">You</div>
                    <div style="line-height: 1.5;">{content}</div>
                </div>
                <div style="font-size: 0.75rem; color: var(--text-secondary); margin-top: 0.25rem;">{timestamp}</div>
            </div>
        </div>
        """
    else:
        # AI response
        persona_icon = "🏗️" if persona == "Roark" else "🖥️"
        persona_color = "var(--steel-light)" if persona == "Roark" else "var(--accent-success)"
        
        message_html = f"""
        <div style="margin: 1rem 0;">
            <div style="display: flex; align-items: flex-start; gap: 0.75rem;">
                <div style="font-size: 1.5rem;">{persona_icon}</div>
                <div style="flex: 1;">
                    <div style="background: var(--void-medium); border: 1px solid var(--border-color); padding: 1rem; border-radius: 12px 12px 12px 4px;">
                        <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
                            <strong style="color: {persona_color};">{persona}</strong>
                            <span style="font-size: 0.75rem; color: var(--text-secondary);">• {timestamp}</span>
                        </div>
                        <div style="color: var(--text-primary); line-height: 1.6;">{content}</div>
                    </div>
                </div>
            </div>
        </div>
        """
    
    st.markdown(message_html, unsafe_allow_html=True)

def render_chat_input():
    """Render chat input field and send button"""
    
    # Input field
    user_input = st.text_input(
        "Message",
        key="blank_chat_input",
        placeholder="Ask a question or start a conversation...",
        label_visibility="collapsed"
    )
    
    # Input controls
    col1, col2, col3, col4 = st.columns([1, 1, 1, 3], gap="small")
    
    with col1:
        if st.button("📤", key="send_message", help="Send Message", use_container_width=True):
            if user_input.strip():
                send_chat_message(user_input)
    
    with col2:
        if st.button("🗑️", key="clear_chat", help="Clear Chat", use_container_width=True):
            clear_chat_history()
    
    with col3:
        if st.button("💾", key="export_chat", help="Export Chat", use_container_width=True):
            export_chat_history()
    
    with col4:
        # Quick prompts
        quick_prompts = [
            "Explain this vulnerability",
            "Suggest next steps",
            "Analyze attack vectors",
            "Review security posture"
        ]
        
        selected_prompt = st.selectbox(
            "Quick Prompts",
            [""] + quick_prompts,
            key="quick_prompts",
            format_func=lambda x: x if x else "Select prompt...",
            label_visibility="collapsed"
        )
        
        if selected_prompt:
            send_chat_message(selected_prompt)

def render_chat_controls():
    """Render chat control panel"""
    
    with st.expander("⚙️ Chat Settings", expanded=False):
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Persona Configuration")
            
            # Persona selection
            personas = ["Roark", "Josie"]
            current_persona = st.session_state.get('persona', 'Roark')
            selected_persona = st.selectbox(
                "AI Persona",
                personas,
                index=personas.index(current_persona) if current_persona in personas else 0
            )
            
            if selected_persona != current_persona:
                st.session_state.persona = selected_persona
                st.rerun()
            
            # Cognitive mode
            modes = ["RECON", "ANALYSIS", "MUTATION", "EXPLOIT"]
            current_mode = st.session_state.get('cognitive_mode', 'RECON')
            selected_mode = st.selectbox(
                "Cognitive Mode",
                modes,
                index=modes.index(current_mode) if current_mode in modes else 0
            )
            
            if selected_mode != current_mode:
                st.session_state.cognitive_mode = selected_mode
                st.rerun()
        
        with col2:
            st.markdown("#### Chat Options")
            
            # Chat settings
            max_messages = st.slider("Max Messages", 10, 100, 50)
            auto_scroll = st.checkbox("Auto-scroll to latest", value=True)
            show_timestamps = st.checkbox("Show timestamps", value=True)
            
            # Apply settings
            if st.button("Apply Settings"):
                st.session_state.chat_settings = {
                    'max_messages': max_messages,
                    'auto_scroll': auto_scroll,
                    'show_timestamps': show_timestamps
                }
                st.success("Settings applied")

def send_chat_message(message: str):
    """Send message to AI and get response"""
    
    if not message.strip():
        return
    
    # Add user message to history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    user_message = {
        'role': 'user',
        'content': message.strip(),
        'timestamp': datetime.now().strftime('%H:%M:%S'),
        'persona': st.session_state.get('persona', 'Roark')
    }
    
    st.session_state.chat_history.append(user_message)
    
    # Get AI response
    ai_response = get_ai_response(message)
    
    # Add AI response to history
    ai_message = {
        'role': 'assistant',
        'content': ai_response,
        'timestamp': datetime.now().strftime('%H:%M:%S'),
        'persona': st.session_state.get('persona', 'Roark')
    }
    
    st.session_state.chat_history.append(ai_message)
    
    # Create SLO entry
    create_slo(
        meta_type="CHAT",
        node_type="ACTION",
        label="Chat Interaction",
        description=f"User asked: {message[:100]}..."
    )
    
    # Limit chat history
    max_messages = st.session_state.get('chat_settings', {}).get('max_messages', 50)
    if len(st.session_state.chat_history) > max_messages:
        st.session_state.chat_history = st.session_state.chat_history[-max_messages:]
    
    st.rerun()

def get_ai_response(message: str) -> str:
    """Get AI response based on current persona and cognitive mode"""
    
    api_client = get_api_client()
    persona = st.session_state.get('persona', 'Roark')
    cognitive_mode = st.session_state.get('cognitive_mode', 'RECON')
    
    if api_client:
        try:
            response = api_client.send_chat_message(message)
            if response:
                return response
        except:
            pass
    
    # Fallback responses based on persona and mode
    fallback_responses = {
        "Roark": {
            "RECON": "Based on my systematic analysis, I recommend a methodical approach to reconnaissance. Let me outline the architectural framework for comprehensive asset enumeration.",
            "ANALYSIS": "Through rigorous analytical frameworks, I can identify patterns and vulnerabilities. Please provide the target data for detailed architectural assessment.",
            "MUTATION": "I will apply systematic mutation techniques to test security boundaries. Each iteration follows precise methodological protocols.",
            "EXPLOIT": "Exploitation requires architectural precision. I will develop a structured approach based on identified vulnerabilities."
        },
        "Josie": {
            "RECON": "Ooh, reconnaissance time! Let's dig in and see what treasures we can uncover. I'm already thinking of creative ways to explore this target!",
            "ANALYSIS": "Let's dive deep and find those hidden gems! I love piecing together the puzzle - there are always unexpected connections to discover.",
            "MUTATION": "Time to get creative! I'll explore some unconventional approaches and see what interesting behaviors we can trigger.",
            "EXPLOIT": "Alright, let's put together something clever! Every system has its weak spots - we just need to think like a creative problem-solver."
        }
    }
    
    # Get persona-specific response
    persona_responses = fallback_responses.get(persona, fallback_responses["Roark"])
    base_response = persona_responses.get(cognitive_mode, persona_responses["RECON"])
    
    # Add context-specific response
    message_lower = message.lower()
    
    if 'vulnerability' in message_lower or 'vuln' in message_lower:
        if persona == "Roark":
            return f"{base_response}\n\nRegarding vulnerabilities: I employ systematic classification based on CVSS scoring and architectural impact assessment. What specific vulnerability class are you investigating?"
        else:
            return f"{base_response}\n\nVulnerabilities are like Easter eggs waiting to be found! Each one tells a story about the system's personality. What kind of vulnerability patterns are you seeing?"
    
    elif 'attack' in message_lower or 'vector' in message_lower:
        if persona == "Roark":
            return f"{base_response}\n\nAttack vector analysis requires comprehensive threat modeling. I map attack surfaces using systematic methodologies. What attack surface are you evaluating?"
        else:
            return f"{base_response}\n\nAttack vectors are like secret passages in a maze - sometimes the most obvious route isn't the most interesting! What creative approaches have you considered?"
    
    elif 'help' in message_lower or 'how' in message_lower:
        if persona == "Roark":
            return f"{base_response}\n\nI provide structured guidance based on established security frameworks. My approach emphasizes systematic methodology and architectural precision. How may I assist your analysis?"
        else:
            return f"{base_response}\n\nI'm here to help you think creatively about security challenges! Sometimes the best solutions come from unexpected angles. What's the specific challenge you're facing?"
    
    else:
        return f"{base_response}\n\n{generate_contextual_response(message, persona, cognitive_mode)}"

def generate_contextual_response(message: str, persona: str, cognitive_mode: str) -> str:
    """Generate contextual response based on message content"""
    
    responses = {
        "Roark": "I require more specific parameters to provide structured analysis. Please elaborate on your security research objectives.",
        "Josie": "That's interesting! I'm already brainstorming some creative approaches. Can you tell me more about what you're looking at?"
    }
    
    base_response = responses.get(persona, responses["Roark"])
    
    # Add some personality-specific follow-up
    follow_ups = {
        "Roark": " My systematic approach will ensure we miss no critical details.",
        "Josie": " There are probably some cool tricks we haven't considered yet!"
    }
    
    return base_response + follow_ups.get(persona, "")

def clear_chat_history():
    """Clear chat history"""
    
    if st.warning("Clear all chat history?"):
        st.session_state.chat_history = []
        st.success("Chat history cleared")
        st.rerun()

def export_chat_history():
    """Export chat history"""
    
    chat_history = st.session_state.get('chat_history', [])
    if not chat_history:
        st.info("No chat history to export")
        return
    
    # Format chat history
    export_data = {
        'exported_at': datetime.now().isoformat(),
        'persona': st.session_state.get('persona', 'Roark'),
        'cognitive_mode': st.session_state.get('cognitive_mode', 'RECON'),
        'chat_history': chat_history
    }
    
    # Create downloadable file
    import json
    st.download_button(
        label="💾 Download Chat History",
        data=json.dumps(export_data, indent=2),
        file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json"
    )

def get_chat_statistics() -> Dict[str, Any]:
    """Get chat usage statistics"""
    
    chat_history = st.session_state.get('chat_history', [])
    
    user_messages = len([m for m in chat_history if m.get('role') == 'user'])
    ai_messages = len([m for m in chat_history if m.get('role') == 'assistant'])
    
    return {
        'total_messages': len(chat_history),
        'user_messages': user_messages,
        'ai_messages': ai_messages,
        'current_persona': st.session_state.get('persona', 'Roark'),
        'current_mode': st.session_state.get('cognitive_mode', 'RECON')
    }
