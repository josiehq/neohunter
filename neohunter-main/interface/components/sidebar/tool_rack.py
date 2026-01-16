"""
NeoHunter Mission Control Sidebar
Left sidebar with bounty inbox, MCP tool rack, file browser, and Hunter's Pulse
"""

import streamlit as st
from datetime import datetime
from core.state import add_xp, check_tool_mastery
from core.theme import create_status_indicator, create_xp_bar, create_metric_card
from core.api import get_api_client

def render_mission_control():
    """Render the mission control sidebar with all tool widgets"""
    
    # Header
    st.markdown("""
    <div style="text-align: center; margin-bottom: 1rem;">
        <h3 style="color: var(--steel-light); margin-bottom: 0.5rem;">🎯 Mission Control</h3>
        <div style="height: 2px; background: linear-gradient(90deg, var(--indigo-primary), var(--steel-primary)); border-radius: 1px;"></div>
    </div>
    """, unsafe_allow_html=True)
    
    # Bounty Inbox Section
    render_bounty_inbox()
    
    # Separator
    st.markdown('<hr style="border: 1px solid var(--border-color); margin: 1rem 0;">', unsafe_allow_html=True)
    
    # MCP Tool Rack Section
    render_mcp_tool_rack()
    
    # Separator
    st.markdown('<hr style="border: 1px solid var(--border-color); margin: 1rem 0;">', unsafe_allow_html=True)
    
    # Hunter's Pulse Section
    render_hunters_pulse()
    
    # Separator
    st.markdown('<hr style="border: 1px solid var(--border-color); margin: 1rem 0;">', unsafe_allow_html=True)
    
    # File Browser Section
    render_file_browser()
    
    # Separator
    st.markdown('<hr style="border: 1px solid var(--border-color); margin: 1rem 0;">', unsafe_allow_html=True)
    
    # Quick Actions
    render_quick_actions()

def render_bounty_inbox():
    """Render the bounty inbox with Kanban/List view"""
    
    st.markdown("""
    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.75rem;">
        <h4 style="color: var(--text-primary); margin: 0; display: flex; align-items: center;">
            📋 Bounty Inbox
        </h4>
        <div class="gentle-breathe">
            <span style="font-size: 0.875rem; background: var(--void-medium); padding: 0.25rem 0.5rem; border-radius: 12px; border: 1px solid var(--border-color);">
                0 New
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # View mode selector
    view_modes = ["List View", "Kanban View"]
    selected_view = st.selectbox(
        "View Mode",
        view_modes,
        key="bounty_view_mode",
        label_visibility="collapsed"
    )
    
    # Get bounty data
    bounty_inbox = st.session_state.get('bounty_inbox', [])
    api_client = get_api_client()
    
    if api_client:
        try:
            # Refresh bounty inbox
            fresh_bounties = api_client.get_bounty_inbox()
            if fresh_bounties:
                st.session_state.bounty_inbox = fresh_bounties
                bounty_inbox = fresh_bounties
        except:
            pass  # Use cached data
    
    # Filter controls
    with st.expander("Filters", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            min_bounty = st.number_input("Min Bounty ($)", min_value=0, value=0, step=100)
        with col2:
            platform_filter = st.multiselect(
                "Platforms",
                ["hackerone", "bugcrowd", "intigriti"],
                default=st.session_state.get('bounty_filters', {}).get('platforms', [])
            )
        
        if st.button("Apply Filters", use_container_width=True):
            st.session_state.bounty_filters = {
                'min_bounty': min_bounty,
                'platforms': platform_filter
            }
            st.rerun()
    
    # Display bounties
    if not bounty_inbox:
        st.markdown("""
        <div class="void-card" style="text-align: center; padding: 1rem; margin: 0.5rem 0;">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">🎯</div>
            <div style="color: var(--text-secondary); font-size: 0.875rem;">No bounties in inbox</div>
            <div style="color: var(--text-secondary); font-size: 0.75rem; margin-top: 0.25rem;">Start hunting to see targets here</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Filter bounties based on current filters
        filters = st.session_state.get('bounty_filters', {})
        filtered_bounties = bounty_inbox
        
        if filters.get('min_bounty', 0) > 0:
            filtered_bounties = [b for b in filtered_bounties if b.get('reward', 0) >= filters['min_bounty']]
        
        if filters.get('platforms'):
            filtered_bounties = [b for b in filtered_bounties if b.get('platform', '').lower() in filters['platforms']]
        
        # Display filtered bounties
        for i, bounty in enumerate(filtered_bounties[:5]):  # Show max 5
            render_bounty_card(bounty, i)
    
    # Add bounty button
    if st.button("🎯 Start Hunting", use_container_width=True, key="start_hunting"):
        # This would trigger the JobHunter subprocess
        if api_client:
            api_client.toggle_hunter(True)
        st.session_state.hunter_status = "hunting"
        st.rerun()

def render_bounty_card(bounty: dict, index: int):
    """Render individual bounty card"""
    
    title = bounty.get('title', 'Unknown Target')
    platform = bounty.get('platform', 'Unknown').title()
    reward = bounty.get('reward', 0)
    difficulty = bounty.get('difficulty', 'Medium')
    scope = bounty.get('scope', [])
    
    # Platform icons
    platform_icons = {
        'hackerone': '🟢',
        'bugcrowd': '🔴',
        'intigriti': '🔵'
    }
    platform_icon = platform_icons.get(platform.lower(), '⚪')
    
    # Difficulty colors
    difficulty_colors = {
        'Easy': 'safe',
        'Medium': 'warning', 
        'Hard': 'danger'
    }
    difficulty_color = difficulty_colors.get(difficulty, 'warning')
    
    # Reward formatting
    reward_text = f"${reward:,}" if reward > 0 else "Variable"
    
    st.markdown(f"""
    <div class="void-card" style="margin: 0.5rem 0; padding: 0.75rem; cursor: pointer; transition: all 0.3s ease;" 
         onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 8px 25px rgba(75, 0, 130, 0.3)';"
         onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='none';">
        <div style="display: flex; justify-content: between; align-items: flex-start; margin-bottom: 0.5rem;">
            <div style="flex: 1;">
                <div style="font-weight: 500; color: var(--text-primary); margin-bottom: 0.25rem; font-size: 0.875rem;">
                    {platform_icon} {title}
                </div>
                <div style="font-size: 0.75rem; color: var(--text-secondary);">
                    {platform} • {len(scope)} scope items
                </div>
            </div>
            <div style="text-align: right;">
                <div style="font-weight: bold; color: var(--accent-success); font-size: 0.875rem;">
                    {reward_text}
                </div>
                <div class="{difficulty_color}" style="font-size: 0.625rem; margin-top: 0.25rem;">
                    {difficulty}
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Action buttons
    col1, col2 = st.columns(2, gap="small")
    
    with col1:
        if st.button("Accept", key=f"accept_bounty_{index}", use_container_width=True):
            if api_client and api_client.accept_bounty(bounty.get('id', '')):
                st.success(f"Accepted: {title}")
                st.rerun()
    
    with col2:
        if st.button("Dismiss", key=f"dismiss_bounty_{index}", use_container_width=True):
            if api_client and api_client.dismiss_bounty(bounty.get('id', '')):
                st.rerun()

def render_mcp_tool_rack():
    """Render MCP tool status with XP tracking"""
    
    st.markdown("""
    <div style="display: flex; align-items: center; margin-bottom: 0.75rem;">
        <h4 style="color: var(--text-primary); margin: 0; display: flex; align-items: center;">
            🔧 Tool Rack
        </h4>
    </div>
    """, unsafe_allow_html=True)
    
    # Get MCP tool status
    mcp_tools = st.session_state.get('mcp_tools', {})
    api_client = get_api_client()
    
    if api_client:
        try:
            tool_status = api_client.get_mcp_tool_status()
            if tool_status:
                mcp_tools.update(tool_status)
        except:
            pass
    
    # Tool definitions
    tools = {
        'burp_suite': {'name': 'Burp Suite', 'icon': '🛡️', 'xp_field': 'burp_suite'},
        'ghidra': {'name': 'Ghidra', 'icon': '🔍', 'xp_field': 'ghidra'},
        'nuclei': {'name': 'Nuclei', 'icon': '⚡', 'xp_field': 'nuclei'},
        'browser_use': {'name': 'Browser Use', 'icon': '🌐', 'xp_field': 'custom_tools'}
    }
    
    # XP tracking
    xp_tracking = st.session_state.get('xp_tracking', {})
    
    for tool_key, tool_info in tools.items():
        tool_data = mcp_tools.get(tool_key, {'status': 'disconnected'})
        status = tool_data.get('status', 'disconnected')
        last_ping = tool_data.get('last_ping')
        
        # Status indicator
        status_color = "active" if status == "connected" else ("warning" if status == "connecting" else "idle")
        status_html = create_status_indicator(status_color, "small")
        
        # XP data
        xp_amount = xp_tracking.get(tool_info['xp_field'], 0)
        mastery_level = st.session_state.get('tool_mastery', {}).get(tool_info['xp_field'], "None")
        
        # Tool card
        with st.container():
            st.markdown(f"""
            <div class="void-card" style="margin: 0.25rem 0; padding: 0.5rem;">
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.5rem;">
                    <div style="display: flex; align-items: center;">
                        <span style="font-size: 1.25rem; margin-right: 0.5rem;">{tool_info['icon']}</span>
                        <div>
                            <div style="font-size: 0.875rem; color: var(--text-primary);">{tool_info['name']}</div>
                            <div style="font-size: 0.625rem; color: var(--text-secondary);">{mastery_level}</div>
                        </div>
                    </div>
                    {status_html}
                </div>
                {create_xp_bar(tool_info['name'], xp_amount, 100)}
            </div>
            """, unsafe_allow_html=True)
            
            # Tool action buttons
            col1, col2 = st.columns(2, gap="small")
            
            with col1:
                if st.button("Connect" if status != "connected" else "Connected", 
                           key=f"connect_{tool_key}", 
                           use_container_width=True,
                           disabled=(status == "connected")):
                    # This would trigger tool connection
                    add_xp(tool_info['xp_field'], 5)
                    st.rerun()
            
            with col2:
                if st.button("Configure", key=f"config_{tool_key}", use_container_width=True):
                    st.info(f"Configure {tool_info['name']}")

def render_hunters_pulse():
    """Render the Hunter's Pulse browser subprocess widget"""
    
    st.markdown("""
    <div style="display: flex; align-items: center; margin-bottom: 0.75rem;">
        <h4 style="color: var(--text-primary); margin: 0; display: flex; align-items: center;">
            🏃 Hunter's Pulse
        </h4>
    </div>
    """, unsafe_allow_html=True)
    
    # Get hunter status
    hunter_status = st.session_state.get('hunter_status', 'idle')
    hunter_stats = st.session_state.get('hunter_stats', {})
    
    # Status mapping
    status_config = {
        'idle': {'icon': '💤', 'color': 'idle', 'description': 'Standing by'},
        'hunting': {'icon': '🔍', 'color': 'warning', 'description': 'Scanning platforms'},
        'processing': {'icon': '⚙️', 'color': 'active', 'description': 'Processing jobs'},
        'locked': {'icon': '🎯', 'color': 'active', 'description': 'Focused hunting'}
    }
    
    current_config = status_config.get(hunter_status, status_config['idle'])
    
    # Status indicator
    status_html = create_status_indicator(current_config['color'], "medium")
    
    # Hunter stats
    jobs_parsed = hunter_stats.get('jobs_parsed', 0)
    applications_sent = hunter_stats.get('applications_sent', 0)
    ignored_scope = hunter_stats.get('ignored_scope', 0)
    
    # Pulse visualization
    pulse_class = "chess-pulse" if hunter_status in ['hunting', 'processing'] else ""
    
    st.markdown(f"""
    <div class="void-card" style="text-align: center; padding: 0.75rem;">
        <div class="{pulse_class}" style="font-size: 2rem; margin-bottom: 0.5rem;">
            {current_config['icon']}
        </div>
        {status_html}
        <div style="font-size: 0.875rem; color: var(--text-primary); margin: 0.5rem 0;">
            {current_config['description']}
        </div>
        <div style="font-size: 0.75rem; color: var(--text-secondary); display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem;">
            <div>📊 {jobs_parsed} parsed</div>
            <div>📤 {applications_sent} sent</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Control buttons
    col1, col2 = st.columns(2, gap="small")
    
    with col1:
        if st.button("Start" if hunter_status == "idle" else "Pause", 
                     key="hunter_toggle", 
                     use_container_width=True):
            api_client = get_api_client()
            new_status = hunter_status != "idle"
            if api_client:
                api_client.toggle_hunter(not new_status)
            st.session_state.hunter_status = "hunting" if not new_status else "idle"
            st.rerun()
    
    with col2:
        if st.button("⚙️", key="hunter_config", use_container_width=True, help="Hunter Settings"):
            st.info("Hunter configuration coming soon")

def render_file_browser():
    """Render file browser for artifacts directory"""
    
    st.markdown("""
    <div style="display: flex; align-items: center; margin-bottom: 0.75rem;">
        <h4 style="color: var(--text-primary); margin: 0; display: flex; align-items: center;">
            📁 File Browser
        </h4>
    </div>
    """, unsafe_allow_html=True)
    
    # Current directory
    current_dir = st.session_state.get('current_directory', str(st.session_state.get('artifacts_dir', './artifacts')))
    
    # Directory navigation
    col1, col2, col3 = st.columns([1, 2, 1], gap="small")
    
    with col1:
        if st.button("⬆️", key="dir_up", help="Go up"):
            import os
            parent_dir = os.path.dirname(current_dir)
            if parent_dir != current_dir:
                st.session_state.current_directory = parent_dir
                st.rerun()
    
    with col2:
        st.text_input("Directory", value=current_dir, key="current_dir_input", label_visibility="collapsed")
    
    with col3:
        if st.button("🔄", key="refresh_dir", help="Refresh"):
            st.rerun()
    
    # File listing (simulated for now)
    files = [
        {'name': 'session_2024_01_15.json', 'type': 'file', 'size': '2.3 KB', 'modified': '2024-01-15 10:30'},
        {'name': 'findings_report.pdf', 'type': 'file', 'size': '1.1 MB', 'modified': '2024-01-15 09:45'},
        {'name': 'screenshots/', 'type': 'dir', 'size': '--', 'modified': '2024-01-15 08:20'},
        {'name': 'exploits/', 'type': 'dir', 'size': '--', 'modified': '2024-01-14 16:15'}
    ]
    
    # Display files
    for file_info in files[:4]:  # Show max 4 items
        file_icon = "📁" if file_info['type'] == 'dir' else "📄"
        file_color = "var(--steel-light)" if file_info['type'] == 'dir' else "var(--text-primary)"
        
        st.markdown(f"""
        <div class="void-card" style="margin: 0.25rem 0; padding: 0.5rem; cursor: pointer;" 
             onmouseover="this.style.backgroundColor='var(--void-medium)';"
             onmouseout="this.style.backgroundColor='transparent';">
            <div style="display: flex; align-items: center; justify-content: space-between;">
                <div style="display: flex; align-items: center;">
                    <span style="margin-right: 0.5rem; font-size: 1rem;">{file_icon}</span>
                    <div>
                        <div style="font-size: 0.875rem; color: {file_color};">{file_info['name']}</div>
                        <div style="font-size: 0.625rem; color: var(--text-secondary);">{file_info['modified']}</div>
                    </div>
                </div>
                <div style="font-size: 0.625rem; color: var(--text-secondary);">
                    {file_info['size']}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

def render_quick_actions():
    """Render quick action buttons"""
    
    st.markdown("""
    <div style="display: flex; align-items: center; margin-bottom: 0.75rem;">
        <h4 style="color: var(--text-primary); margin: 0; display: flex; align-items: center;">
            ⚡ Quick Actions
        </h4>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick action buttons
    actions = [
        {"icon": "🆕", "label": "New Session", "action": "new_session"},
        {"icon": "💾", "label": "Save Template", "action": "save_template"},
        {"icon": "📊", "label": "Export Report", "action": "export_report"},
        {"icon": "🛑", "label": "Kill Switch", "action": "kill_switch", "danger": True}
    ]
    
    for action in actions:
        button_type = "primary" if not action.get("danger") else "secondary"
        button_color = "background: linear-gradient(135deg, var(--indigo-primary) 0%, var(--steel-primary) 100%);" if not action.get("danger") else "background: var(--accent-danger);"
        
        if st.button(f"{action['icon']} {action['label']}", 
                    key=f"quick_action_{action['action']}", 
                    use_container_width=True):
            
            if action['action'] == 'kill_switch':
                # Danger action - require confirmation
                if st.warning("Are you sure you want to activate the kill switch?"):
                    api_client = get_api_client()
                    if api_client and api_client.activate_kill_switch():
                        st.success("Kill switch activated")
                    else:
                        st.error("Failed to activate kill switch")
            
            elif action['action'] == 'new_session':
                # Create new session
                from core.state import initialize_session_state
                initialize_session_state()
                st.rerun()
            
            elif action['action'] == 'save_template':
                # Save current session as template
                template_name = st.text_input("Template Name")
                if template_name:
                    from core.state import save_session_template
                    template_id = save_session_template(template_name)
                    st.success(f"Template saved: {template_name}")
            
            elif action['action'] == 'export_report':
                # Export findings report
                st.info("Export functionality coming soon")
