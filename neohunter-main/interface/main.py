#!/usr/bin/env python3
"""
NeoHunter - Elite Bug Bounty Agent Dashboard
Main entry point with persona selection and theme initialization
"""

import streamlit as st
import sys
import os
import asyncio
from pathlib import Path

# Add interface modules to path
sys.path.append(str(Path(__file__).parent))

# Import core modules
from core.state import initialize_session_state
from core.theme import apply_indigo_steel_theme
from core.api import initialize_api_client
from components.hud.header import render_hud_header
from components.sidebar.tool_rack import render_mission_control
from components.workspace.tabs import render_main_workspace
from components.dialogue.copilot import render_copilot_panel

def main():
    """Main application entry point"""
    
    # Initialize session state
    initialize_session_state()
    
    # Apply the indigo gradient steel theme
    apply_indigo_steel_theme()
    
    # Page configuration
    st.set_page_config(
        page_title="NeoHunter - Elite Bug Bounty Agent",
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            'Get Help': None,
            'Report a bug': None,
            'About': "NeoHunter - Cognitive Bug Bounty Hunting at Scale"
        }
    )
    
    # Custom CSS for animations and styling
    st.markdown("""
    <style>
        /* Chess piece-like click feedback */
        .stButton > button {
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            transform: translateY(0px);
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(75, 0, 130, 0.3);
        }
        
        .stButton > button:active {
            transform: translateY(0px) scale(0.98);
            transition: all 0.1s ease;
        }
        
        /* Smooth transitions for all elements */
        * {
            transition: all 0.2s ease-in-out !important;
        }
        
        /* Chess piece-style loading animation */
        @keyframes chessMove {
            0% { transform: scale(1) rotate(0deg); }
            50% { transform: scale(1.05) rotate(1deg); }
            100% { transform: scale(1) rotate(0deg); }
        }
        
        .chess-pulse {
            animation: chessMove 2s ease-in-out infinite;
        }
        
        /* Window-like animations */
        .window-slide-in {
            animation: slideInFromRight 0.6s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        @keyframes slideInFromRight {
            0% { transform: translateX(100%); opacity: 0; }
            100% { transform: translateX(0); opacity: 1; }
        }
        
        /* Subtle breathing effect for indicators */
        @keyframes breathe {
            0%, 100% { opacity: 0.7; }
            50% { opacity: 1; }
        }
        
        .breathe { animation: breathe 3s ease-in-out infinite; }
        
        /* Gradient steel styling */
        .steel-gradient {
            background: linear-gradient(135deg, #4B0082 0%, #4682B4 100%);
            border-radius: 8px;
            padding: 1rem;
        }
        
        .void-bg {
            background-color: #0a0a0a;
            color: #e0e0e0;
        }
        
        /* Hide default streamlit elements */
        #MainMenu {visibility: hidden;}
        #stDecoration {display: none;}
        #statusText {visibility: hidden;}
        #scorecardText {visibility: hidden;}
        #blockContainer {max-width: 100% !important;}
    </style>
    """, unsafe_allow_html=True)
    
    # Initialize API client
    if 'api_client' not in st.session_state:
        st.session_state.api_client = initialize_api_client()
    
    # Main application layout
    col1, col2 = st.columns([1, 4], gap="medium")
    
    with col1:
        # Mission Control Sidebar
        with st.container():
            st.markdown('<div class="window-slide-in">', unsafe_allow_html=True)
            render_mission_control()
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        # Main workspace area
        with st.container():
            # HUD Header
            st.markdown('<div class="window-slide-in">', unsafe_allow_html=True)
            render_hud_header()
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Main workspace tabs
            st.markdown('<div class="window-slide-in" style="margin-top: 1rem;">', unsafe_allow_html=True)
            render_main_workspace()
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Co-pilot panel (collapsible)
    with st.sidebar:
        render_copilot_panel()
    
    # Connection status
    if st.session_state.get('api_connected', False):
        st.success("🟢 Connected to NeoHunter Orchestrator")
    else:
        st.warning("🟡 Connecting to Orchestrator...")
        # Try to reconnect
        if st.button("🔄 Reconnect", use_container_width=True):
            st.rerun()

if __name__ == "__main__":
    main()
