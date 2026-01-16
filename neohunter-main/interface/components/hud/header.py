"""
NeoHunter HUD Header Component
Top bar with scope guardian, cognitive modes, persona, timer, resources, OCR status, and token usage
"""

import streamlit as st
from datetime import datetime, timedelta
from core.state import get_pomodoro_status, start_pomodoro, stop_pomodoro
from core.theme import create_status_indicator, create_metric_card
from core.api import get_api_client

def render_hud_header():
    """Render the HUD header with all monitoring and control elements"""
    
    # Create the main header container
    col1, col2, col3, col4, col5, col6 = st.columns([1, 1.2, 1, 1, 1, 1], gap="small")
    
    with col1:
        render_scope_guardian()
    
    with col2:
        render_cognitive_mode_selector()
    
    with col3:
        render_persona_indicator()
    
    with col4:
        render_pomodoro_timer()
    
    with col5:
        render_resource_monitor()
    
    with col6:
        render_status_indicators()

def render_scope_guardian():
    """Render the Scope Guardian with pulsating shield"""
    
    safety_level = st.session_state.get('scope_guardian', {}).get('safety_level', 'safe')
    current_scope = st.session_state.get('scope_guardian', {}).get('current_scope', [])
    
    # Status colors
    status_color = "safe" if safety_level == "safe" else ("warning" if safety_level == "warning" else "danger")
    
    # Shield icon based on status
    shield_icon = "🛡️" if status_color == "safe" else ("⚠️" if status_color == "warning" else "🚨")
    
    # Create status indicator
    status_html = create_status_indicator(status_color, "medium")
    
    # Scope info
    scope_count = len(current_scope)
    scope_text = f"Scope: {scope_count} targets" if scope_count > 0 else "No scope defined"
    
    st.markdown(f"""
    <div class="void-card" style="padding: 0.75rem; text-align: center;">
        <div class="shield-pulse" style="font-size: 1.5rem; margin-bottom: 0.5rem;">{shield_icon}</div>
        {status_html}
        <div style="font-size: 0.75rem; color: var(--text-secondary); margin-top: 0.25rem;">{scope_text}</div>
    </div>
    """, unsafe_allow_html=True)

def render_cognitive_mode_selector():
    """Render cognitive mode selector with smooth transitions"""
    
    modes = {
        "RECON": {"name": "🔍 Reconnaissance", "color": "safe"},
        "ANALYSIS": {"name": "🧠 Analysis", "color": "active"},
        "MUTATION": {"name": "🔄 Mutation", "color": "warning"},
        "EXPLOIT": {"name": "💥 Exploitation", "color": "danger"}
    }
    
    current_mode = st.session_state.get('cognitive_mode', 'RECON')
    
    # Mode selector
    mode_options = list(modes.keys())
    mode_labels = [modes[mode]["name"] for mode in mode_options]
    
    selected_mode = st.selectbox(
        "Cognitive Mode",
        mode_options,
        format_func=lambda x: modes[x]["name"],
        index=mode_options.index(current_mode) if current_mode in mode_options else 0,
        key="cognitive_mode_selector",
        label_visibility="collapsed"
    )
    
    # Update session state if changed
    if selected_mode != current_mode:
        st.session_state.cognitive_mode = selected_mode
    
    # Display current mode with color coding
    current_info = modes[current_mode]
    status_html = create_status_indicator(current_info["color"], "small")
    
    st.markdown(f"""
    <div class="void-card" style="padding: 0.75rem; text-align: center;">
        <div style="font-size: 0.875rem; margin-bottom: 0.5rem; color: var(--text-primary);">Cognitive Mode</div>
        {status_html}
        <div style="font-size: 0.75rem; color: var(--text-secondary);">{current_info["name"]}</div>
    </div>
    """, unsafe_allow_html=True)

def render_persona_indicator():
    """Render persona indicator with subtle state changes"""
    
    persona = st.session_state.get('persona', 'Roark')
    
    # Persona icons and descriptions
    personas = {
        "Roark": {"icon": "🏗️", "description": "Architectural Precision"},
        "Josie": {"icon": "🖥️", "description": "Hacker-Kinetic"}
    }
    
    current_info = personas.get(persona, personas["Roark"])
    
    # Persona selector (dropdown)
    persona_options = list(personas.keys())
    selected_persona = st.selectbox(
        "Persona",
        persona_options,
        index=persona_options.index(persona) if persona in persona_options else 0,
        key="persona_selector",
        format_func=lambda x: f"{personas[x]['icon']} {x}",
        label_visibility="collapsed"
    )
    
    # Update session state if changed
    if selected_persona != persona:
        st.session_state.persona = selected_persona
    
    # Display current persona
    st.markdown(f"""
    <div class="void-card" style="padding: 0.75rem; text-align: center;">
        <div class="gentle-breathe" style="font-size: 1.5rem; margin-bottom: 0.5rem;">{current_info["icon"]}</div>
        <div style="font-size: 0.75rem; color: var(--text-primary); margin-bottom: 0.25rem;">{persona}</div>
        <div style="font-size: 0.625rem; color: var(--text-secondary);">{current_info["description"]}</div>
    </div>
    """, unsafe_allow_html=True)

def render_pomodoro_timer():
    """Render pomodoro timer with smooth countdown animations"""
    
    # Timer controls
    timer_options = [30, 60, 120, 240, 300, 480]  # 30m, 1h, 2h, 4h, 5h, 8h
    timer_labels = [f"{m//60}h {m%60:02d}m" if m >= 60 else f"{m}m" for m in timer_options]
    
    current_duration = st.session_state.get('pomodoro_duration', 60)
    duration_index = timer_options.index(current_duration) if current_duration in timer_options else 1
    
    # Timer status
    pomodoro_status = get_pomodoro_status()
    is_active = pomodoro_status.get('active', False)
    
    if is_active:
        remaining_seconds = pomodoro_status.get('remaining_seconds', 0)
        minutes = remaining_seconds // 60
        seconds = remaining_seconds % 60
        time_display = f"{minutes:02d}:{seconds:02d}"
        timer_state = "active"
    else:
        time_display = "00:00"
        timer_state = "inactive"
    
    # Timer control buttons
    col_timer1, col_timer2 = st.columns(2, gap="small")
    
    with col_timer1:
        if st.button("⏰" if not is_active else "⏸️", 
                     key="timer_toggle", 
                     help="Start/Stop Timer",
                     use_container_width=True):
            if is_active:
                stop_pomodoro()
            else:
                selected_duration = st.selectbox(
                    "Timer Duration",
                    timer_options,
                    index=duration_index,
                    key="timer_duration_selector",
                    format_func=lambda x: timer_labels[timer_options.index(x)],
                    label_visibility="collapsed"
                )
                start_pomodoro(selected_duration)
            st.rerun()
    
    with col_timer2:
        # Display timer duration selector when not active
        if not is_active:
            selected_duration = st.selectbox(
                "Duration",
                timer_options,
                index=duration_index,
                key="timer_duration_display",
                format_func=lambda x: timer_labels[timer_options.index(x)],
                label_visibility="collapsed"
            )
            if selected_duration != current_duration:
                st.session_state.pomodoro_duration = selected_duration
    
    # Timer display
    timer_color = "active" if is_active else "idle"
    timer_html = create_status_indicator(timer_color, "small")
    
    # Show fatigue warning for long sessions
    fatigue_warning = ""
    if current_duration >= 300:  # 5+ hours
        fatigue_warning = "⚠️"
    
    st.markdown(f"""
    <div class="void-card" style="padding: 0.5rem; text-align: center;">
        <div style="font-size: 1.25rem; font-weight: bold; font-family: 'JetBrains Mono', monospace; margin-bottom: 0.25rem;">
            {time_display} {fatigue_warning}
        </div>
        {timer_html}
        <div style="font-size: 0.625rem; color: var(--text-secondary);">Pomodoro</div>
    </div>
    """, unsafe_allow_html=True)

def render_resource_monitor():
    """Render resource monitoring with live updating"""
    
    # Get current resource data
    resources = st.session_state.get('resource_monitor', {})
    
    # API call to get real-time data
    api_client = get_api_client()
    if api_client:
        try:
            system_stats = api_client.get_system_stats()
            if system_stats:
                resources.update(system_stats.get('metrics', {}))
        except:
            pass  # Use cached data if API fails
    
    # Resource metrics
    goroutines = resources.get('goroutines', 0)
    memory_mb = resources.get('memory_mb', 0)
    token_usage = resources.get('token_usage', 0)
    session_cost = resources.get('session_cost', 0.0)
    
    # Display as compact metrics
    st.markdown(f"""
    <div class="void-card" style="padding: 0.75rem; text-align: center;">
        <div style="font-size: 0.75rem; margin-bottom: 0.5rem; color: var(--text-primary);">System Resources</div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.25rem; font-size: 0.625rem;">
            <div>⚡ {goroutines}</div>
            <div>💾 {memory_mb}MB</div>
            <div>🔤 {token_usage:,}</div>
            <div>💰 ${session_cost:.2f}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_status_indicators():
    """Render various status indicators (OCR, API connection, etc.)"""
    
    # OCR status
    ocr_active = st.session_state.get('ocr_active', False)
    ocr_status = create_status_indicator("active" if ocr_active else "idle", "small")
    
    # API connection status
    api_connected = st.session_state.get('api_connected', False)
    api_status = create_status_indicator("active" if api_connected else "idle", "small")
    
    # Token usage ticker (rolling number effect)
    resources = st.session_state.get('resource_monitor', {})
    token_usage = resources.get('token_usage', 0)
    
    # Hunter's Pulse status
    hunter_status = st.session_state.get('hunter_status', 'idle')
    hunter_color = {
        'idle': 'idle',
        'hunting': 'warning',
        'processing': 'active',
        'locked': 'active'
    }.get(hunter_status, 'idle')
    hunter_status_html = create_status_indicator(hunter_color, "small")
    
    # Compile all status indicators
    st.markdown(f"""
    <div class="void-card" style="padding: 0.75rem; text-align: center;">
        <div style="font-size: 0.75rem; margin-bottom: 0.5rem; color: var(--text-primary);">System Status</div>
        <div style="display: flex; flex-direction: column; gap: 0.25rem; font-size: 0.625rem;">
            <div style="display: flex; align-items: center; justify-content: center;">
                {ocr_status}
                <span>OCR</span>
            </div>
            <div style="display: flex; align-items: center; justify-content: center;">
                {api_status}
                <span>API</span>
            </div>
            <div style="display: flex; align-items: center; justify-content: center;">
                {hunter_status_html}
                <span>Hunter</span>
            </div>
        </div>
        <div style="font-size: 0.75rem; margin-top: 0.5rem; font-family: 'JetBrains Mono', monospace; color: var(--steel-light);">
            {token_usage:,} tokens
        </div>
    </div>
    """, unsafe_allow_html=True)

def check_pomodoro_completion():
    """Check if pomodoro timer completed and trigger notification"""
    pomodoro_status = get_pomodoro_status()
    
    if pomodoro_status.get('completed', False):
        # Show completion notification
        st.success("🍅 Pomodoro Complete! Time for a break.")
        
        # Play completion sound (if implemented)
        # This would integrate with the audio system
        
        # Reset timer
        st.session_state.pomodoro_active = False
        st.session_state.pomodoro_end_time = None
        
        return True
    
    return False

def update_hud_data():
    """Update HUD data from various sources"""
    
    # Update resource monitoring
    api_client = get_api_client()
    if api_client and api_client.ws_connected:
        try:
            system_stats = api_client.get_system_stats()
            if system_stats:
                st.session_state.resource_monitor.update(system_stats.get('metrics', {}))
        except:
            pass
    
    # Check for pomodoro completion
    check_pomodoro_completion()
    
    # Update Hunter's Pulse stats
    if api_client:
        try:
            hunter_stats = api_client.get_hunter_stats()
            if hunter_stats:
                st.session_state.hunter_stats.update(hunter_stats)
        except:
            pass
