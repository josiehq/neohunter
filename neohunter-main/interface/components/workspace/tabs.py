"""
NeoHunter Main Workspace Tabs
Center stage with Quest Log, Terminal, Canvas, and Blank Chat tabs
"""

import streamlit as st
from components.workspace.quest_log import render_quest_log
from components.workspace.terminal import render_terminal
from components.workspace.canvas import render_slo_canvas
from components.workspace.blank_chat import render_blank_chat
from core.theme import apply_component_styling

def render_main_workspace():
    """Render the main workspace with tabbed interface"""
    
    # Tab definitions with icons and descriptions
    tabs_config = {
        "quest_log": {
            "icon": "📋",
            "title": "Quest Log", 
            "description": "Bounty management and progress tracking"
        },
        "terminal": {
            "icon": "💻",
            "title": "Terminal",
            "description": "Fresh shell environment"
        },
        "canvas": {
            "icon": "🎨",
            "title": "Logic Canvas",
            "description": "SLO decision tree visualization"
        },
        "blank_chat": {
            "icon": "💬",
            "title": "Blank Chat",
            "description": "Distraction-free AI interaction"
        }
    }
    
    # Create tab interface
    tab_titles = []
    tab_keys = []
    for key, config in tabs_config.items():
        tab_titles.append(f"{config['icon']} {config['title']}")
        tab_keys.append(key)
    
    # Session state for active tab
    if 'active_workspace_tab' not in st.session_state:
        st.session_state.active_workspace_tab = "quest_log"
    
    # Render tabs
    tab1, tab2, tab3, tab4 = st.tabs(tab_titles)
    
    # Tab 1: Quest Log
    with tab1:
        st.markdown("### 📋 Quest Log")
        st.markdown("*Bounty management and progress tracking*")
        st.markdown("---")
        render_quest_log()
    
    # Tab 2: Terminal
    with tab2:
        st.markdown("### 💻 Terminal")
        st.markdown("*Fresh shell environment*")
        st.markdown("---")
        render_terminal()
    
    # Tab 3: Canvas (SLO Logic Tree)
    with tab3:
        st.markdown("### 🎨 Logic Canvas")
        st.markdown("*SLO decision tree visualization*")
        st.markdown("---")
        render_slo_canvas()
    
    # Tab 4: Blank Chat
    with tab4:
        st.markdown("### 💬 Blank Chat")
        st.markdown("*Distraction-free AI interaction*")
        st.markdown("---")
        render_blank_chat()

def render_tab_content(tab_key: str):
    """Render content for a specific tab"""
    
    if tab_key == "quest_log":
        render_quest_log()
    elif tab_key == "terminal":
        render_terminal()
    elif tab_key == "canvas":
        render_slo_canvas()
    elif tab_key == "blank_chat":
        render_blank_chat()

def get_tab_info(tab_key: str) -> dict:
    """Get information about a specific tab"""
    tabs_config = {
        "quest_log": {
            "icon": "📋",
            "title": "Quest Log", 
            "description": "Bounty management and progress tracking",
            "component": render_quest_log
        },
        "terminal": {
            "icon": "💻",
            "title": "Terminal",
            "description": "Fresh shell environment",
            "component": render_terminal
        },
        "canvas": {
            "icon": "🎨",
            "title": "Logic Canvas",
            "description": "SLO decision tree visualization",
            "component": render_slo_canvas
        },
        "blank_chat": {
            "icon": "💬",
            "title": "Blank Chat",
            "description": "Distraction-free AI interaction",
            "component": render_blank_chat
        }
    }
    
    return tabs_config.get(tab_key, {})

def switch_to_tab(tab_key: str):
    """Switch to a specific tab"""
    st.session_state.active_workspace_tab = tab_key

def get_active_tab() -> str:
    """Get currently active tab"""
    return st.session_state.get('active_workspace_tab', 'quest_log')

def render_tab_navigation():
    """Render custom tab navigation with chess piece-like animations"""
    
    active_tab = get_active_tab()
    tabs_config = get_tab_info(None)  # This will return all configs
    
    # Create navigation buttons
    cols = st.columns(len(tabs_config), gap="small")
    
    for i, (tab_key, config) in enumerate(tabs_config.items()):
        with cols[i]:
            is_active = tab_key == active_tab
            
            # Button styling based on active state
            if is_active:
                button_style = """
                background: linear-gradient(135deg, var(--indigo-primary) 0%, var(--steel-primary) 100%);
                border: 2px solid var(--steel-light);
                color: white;
                transform: translateY(-2px);
                """
            else:
                button_style = """
                background: var(--void-medium);
                border: 1px solid var(--border-color);
                color: var(--text-primary);
                """
            
            # Render navigation button
            if st.button(
                f"{config['icon']}\n{config['title']}", 
                key=f"nav_{tab_key}",
                help=config['description'],
                use_container_width=True
            ):
                switch_to_tab(tab_key)
                st.rerun()
            
            # Add custom CSS for the button
            st.markdown(f"""
            <style>
            div[data-testid="stButton"] > button[key="nav_{tab_key}"] {{
                {button_style}
                border-radius: 8px;
                padding: 0.5rem;
                font-size: 0.875rem;
                font-weight: 500;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                text-align: center;
                white-space: pre-line;
            }}
            
            div[data-testid="stButton"] > button[key="nav_{tab_key}"]:hover {{
                transform: translateY(-2px);
                box-shadow: 0 8px 25px rgba(75, 0, 130, 0.3);
            }}
            </style>
            """, unsafe_allow_html=True)

def render_workspace_header():
    """Render workspace header with tab navigation and controls"""
    
    # Header with active tab info
    active_tab = get_active_tab()
    tab_info = get_tab_info(active_tab)
    
    col1, col2, col3 = st.columns([2, 3, 1], gap="medium")
    
    with col1:
        # Active tab title
        if tab_info:
            st.markdown(f"""
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                <span style="font-size: 1.5rem;">{tab_info['icon']}</span>
                <div>
                    <h3 style="margin: 0; color: var(--steel-light);">{tab_info['title']}</h3>
                    <p style="margin: 0; font-size: 0.875rem; color: var(--text-secondary);">{tab_info['description']}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        # Tab navigation
        render_tab_navigation()
    
    with col3:
        # Workspace controls
        render_workspace_controls()

def render_workspace_controls():
    """Render workspace control buttons"""
    
    # Control buttons
    col1, col2 = st.columns(2, gap="small")
    
    with col1:
        if st.button("🔄", key="refresh_workspace", help="Refresh Current Tab", use_container_width=True):
            st.rerun()
    
    with col2:
        if st.button("⚙️", key="workspace_settings", help="Workspace Settings", use_container_width=True):
            st.info("Workspace settings coming soon")

def render_workspace_container(content_func):
    """Render a content area with proper styling and animations"""
    
    # Create the container with styling
    st.markdown("""
    <div class="window-slide-in" style="
        background: var(--void-medium);
        border: 1px solid var(--border-color);
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        min-height: 400px;
        backdrop-filter: blur(10px);
    ">
    """, unsafe_allow_html=True)
    
    # Render the content
    content_func()
    
    # Close container
    st.markdown("</div>", unsafe_allow_html=True)

def render_empty_state(tab_key: str, message: str = None, icon: str = "📄"):
    """Render an empty state for a tab"""
    
    if not message:
        tab_info = get_tab_info(tab_key)
        if tab_info:
            message = f"No {tab_info['title'].lower()} data available. Start by creating a new session or loading existing data."
        else:
            message = "No data available."
    
    st.markdown(f"""
    <div class="void-card" style="
        text-align: center; 
        padding: 3rem 1rem; 
        margin: 2rem 0;
        background: var(--void-medium);
        border: 2px dashed var(--border-color);
        border-radius: 12px;
    ">
        <div style="font-size: 4rem; margin-bottom: 1rem; opacity: 0.5;">{icon}</div>
        <h3 style="color: var(--text-primary); margin-bottom: 1rem;">Empty State</h3>
        <p style="color: var(--text-secondary); max-width: 400px; margin: 0 auto; line-height: 1.6;">
            {message}
        </p>
    </div>
    """, unsafe_allow_html=True)

def create_tab_shortcut(shortcut: str, tab_key: str):
    """Create keyboard shortcut for tab switching"""
    
    shortcuts = {
        "ctrl+1": "quest_log",
        "ctrl+2": "terminal", 
        "ctrl+3": "canvas",
        "ctrl+4": "blank_chat"
    }
    
    target_tab = shortcuts.get(shortcut.lower())
    if target_tab and target_tab == tab_key:
        return True
    return False

def render_workspace_shortcuts():
    """Render keyboard shortcuts help"""
    
    with st.expander("⌨️ Keyboard Shortcuts", expanded=False):
        shortcuts_info = [
            ("Ctrl+1", "Quest Log", "📋"),
            ("Ctrl+2", "Terminal", "💻"),
            ("Ctrl+3", "Logic Canvas", "🎨"),
            ("Ctrl+4", "Blank Chat", "💬"),
            ("Ctrl+N", "New Session", "🆕"),
            ("Ctrl+S", "Save Template", "💾"),
            ("Ctrl+K", "Kill Switch", "🛑")
        ]
        
        for shortcut, description, icon in shortcuts_info:
            col1, col2 = st.columns([1, 3])
            with col1:
                st.code(shortcut)
            with col2:
                st.markdown(f"{icon} {description}")

def get_workspace_metrics() -> dict:
    """Get metrics for the current workspace"""
    
    active_tab = get_active_tab()
    
    metrics = {
        'active_tab': active_tab,
        'session_duration': 0,  # Calculate from session start
        'commands_executed': 0,  # From terminal history
        'slo_nodes_created': 0,  # From canvas data
        'chat_messages': 0,  # From chat history
        'bounties_managed': 0  # From quest log
    }
    
    # Calculate actual metrics from session state
    if 'slo_canvas_data' in st.session_state:
        metrics['slo_nodes_created'] = len(st.session_state.slo_canvas_data.get('nodes', []))
    
    if 'chat_history' in st.session_state:
        metrics['chat_messages'] = len(st.session_state.chat_history)
    
    if 'bounty_inbox' in st.session_state:
        metrics['bounties_managed'] = len(st.session_state.bounty_inbox)
    
    return metrics

def render_workspace_metrics():
    """Render workspace metrics in the header"""
    
    metrics = get_workspace_metrics()
    
    st.markdown(f"""
    <div style="
        display: flex; 
        gap: 1rem; 
        font-size: 0.75rem; 
        color: var(--text-secondary);
        justify-content: flex-end;
        align-items: center;
    ">
        <span>📊 {metrics['slo_nodes_created']} nodes</span>
        <span>💬 {metrics['chat_messages']} messages</span>
        <span>🎯 {metrics['bounties_managed']} bounties</span>
    </div>
    """, unsafe_allow_html=True)
