"""
NeoHunter Theme Engine - Indigo Gradient Steel
Handles dynamic theming, CSS injection, and animation system
"""

import streamlit as st
from typing import Dict, Any

def apply_indigo_steel_theme():
    """Apply the unified indigo gradient steel theme with chess piece-like animations"""
    
    # Core CSS with indigo gradient steel theme
    theme_css = """
    <style>
    /* === INDIGO GRADIENT STEEL THEME === */
    
    /* Root variables for consistent theming */
    :root {
        --indigo-primary: #4B0082;
        --indigo-secondary: #6366f1;
        --steel-primary: #4682B4;
        --steel-secondary: #5a9fd4;
        --void-black: #0a0a0a;
        --void-dark: #1a1a1a;
        --void-medium: #2a2a2a;
        --steel-light: #b0c4de;
        --text-primary: #e0e0e0;
        --text-secondary: #a0a0a0;
        --accent-success: #00ff9d;
        --accent-warning: #ffa500;
        --accent-danger: #ff0055;
        --border-color: #404040;
        --shadow-color: rgba(75, 0, 130, 0.3);
    }
    
    /* Global styling */
    .stApp {
        background: linear-gradient(135deg, var(--void-black) 0%, var(--void-dark) 50%, var(--void-medium) 100%);
        color: var(--text-primary);
        font-family: 'Inter', sans-serif;
    }
    
    /* Typography */
    h1, h2, h3, h4, h5, h6 {
        color: var(--steel-light);
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    
    code, pre {
        font-family: 'JetBrains Mono', 'Consolas', monospace;
        background: var(--void-medium);
        border: 1px solid var(--border-color);
        border-radius: 4px;
        color: var(--steel-light);
    }
    
    /* === CHESS PIECE-LIKE ANIMATIONS === */
    
    /* Smooth, weighty transitions - like moving chess pieces */
    * {
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    
    /* Button interactions - solid, precise, satisfying */
    .stButton > button {
        background: linear-gradient(135deg, var(--indigo-primary) 0%, var(--steel-primary) 100%);
        border: 2px solid var(--steel-light);
        border-radius: 8px;
        color: var(--text-primary);
        font-weight: 500;
        letter-spacing: 0.5px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 12px 35px var(--shadow-color);
        border-color: var(--accent-success);
    }
    
    .stButton > button:active {
        transform: translateY(-1px) scale(0.98);
        transition: all 0.1s ease;
    }
    
    /* Chess piece-style loading and state changes */
    @keyframes chessPieceMove {
        0% { 
            transform: scale(1) rotate(0deg);
            opacity: 0.8;
        }
        50% { 
            transform: scale(1.05) rotate(2deg);
            opacity: 1;
            box-shadow: 0 8px 25px var(--shadow-color);
        }
        100% { 
            transform: scale(1) rotate(0deg);
            opacity: 0.8;
        }
    }
    
    @keyframes gentleBreathe {
        0%, 100% { 
            opacity: 0.7;
            transform: scale(1);
        }
        50% { 
            opacity: 1;
            transform: scale(1.02);
        }
    }
    
    @keyframes slideInFromRight {
        0% { 
            transform: translateX(100%);
            opacity: 0;
            filter: blur(2px);
        }
        100% { 
            transform: translateX(0);
            opacity: 1;
            filter: blur(0);
        }
    }
    
    @keyframes pulseShield {
        0%, 100% {
            opacity: 0.7;
            transform: scale(1);
        }
        50% {
            opacity: 1;
            transform: scale(1.05);
        }
    }
    
    /* Animation classes */
    .chess-pulse {
        animation: chessPieceMove 3s ease-in-out infinite;
    }
    
    .gentle-breathe {
        animation: gentleBreathe 4s ease-in-out infinite;
    }
    
    .window-slide-in {
        animation: slideInFromRight 0.8s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .shield-pulse {
        animation: pulseShield 2s ease-in-out infinite;
    }
    
    /* === STEEL GRADIENT ELEMENTS === */
    
    .steel-gradient-bg {
        background: linear-gradient(135deg, var(--indigo-primary) 0%, var(--steel-primary) 100%);
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid var(--steel-light);
        box-shadow: 0 4px 15px rgba(75, 0, 130, 0.2);
    }
    
    .indigo-steel-border {
        border: 2px solid;
        border-image: linear-gradient(135deg, var(--indigo-primary), var(--steel-primary)) 1;
        border-radius: 8px;
    }
    
    .void-card {
        background: var(--void-medium);
        border: 1px solid var(--border-color);
        border-radius: 8px;
        padding: 1rem;
        backdrop-filter: blur(10px);
    }
    
    /* === STATUS INDICATORS === */
    
    .status-safe {
        color: var(--accent-success);
        border-color: var(--accent-success);
    }
    
    .status-warning {
        color: var(--accent-warning);
        border-color: var(--accent-warning);
    }
    
    .status-danger {
        color: var(--accent-danger);
        border-color: var(--accent-danger);
    }
    
    /* === GAMIFICATION ELEMENTS === */
    
    .xp-bar {
        background: var(--void-dark);
        border-radius: 4px;
        overflow: hidden;
        border: 1px solid var(--border-color);
    }
    
    .xp-fill {
        background: linear-gradient(90deg, var(--indigo-primary), var(--steel-primary));
        height: 8px;
        border-radius: 4px;
        transition: width 0.8s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    /* === SIDEBAR STYLING === */
    
    .css-1d391kg {
        background: linear-gradient(180deg, var(--void-dark) 0%, var(--void-medium) 100%);
        border-right: 2px solid var(--border-color);
    }
    
    /* === MODAL AND OVERLAY STYLING === */
    
    .modal-overlay {
        background: rgba(10, 10, 10, 0.9);
        backdrop-filter: blur(10px);
        border: 1px solid var(--steel-light);
        border-radius: 12px;
    }
    
    /* === TERMINAL STYLING === */
    
    .terminal-window {
        background: var(--void-black);
        border: 2px solid var(--steel-primary);
        border-radius: 8px;
        font-family: 'JetBrains Mono', monospace;
    }
    
    /* === INPUT STYLING === */
    
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > div {
        background: var(--void-medium);
        border: 2px solid var(--border-color);
        border-radius: 6px;
        color: var(--text-primary);
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus,
    .stSelectbox > div > div > div:focus-within {
        border-color: var(--steel-primary);
        box-shadow: 0 0 0 3px rgba(70, 130, 180, 0.1);
    }
    
    /* === PROGRESS BARS === */
    
    .stProgress > div > div > div {
        background: linear-gradient(90deg, var(--indigo-primary), var(--steel-primary));
        border-radius: 4px;
    }
    
    /* === METRICS === */
    
    .metric-card {
        background: var(--void-medium);
        border: 1px solid var(--border-color);
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        border-color: var(--steel-primary);
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(75, 0, 130, 0.2);
    }
    
    /* === TOOLTIP STYLING === */
    
    .tooltip {
        background: var(--void-dark);
        border: 1px solid var(--steel-light);
        border-radius: 6px;
        padding: 0.5rem;
        font-size: 0.875rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
    }
    
    /* === HIDE DEFAULT ELEMENTS === */
    
    #MainMenu {visibility: hidden;}
    #stDecoration {display: none;}
    #statusText {visibility: hidden;}
    #scorecardText {visibility: hidden;}
    #blockContainer {max-width: 100% !important;}
    .stDeployButton {display: none;}
    
    /* === RESPONSIVE DESIGN === */
    
    @media (max-width: 768px) {
        .steel-gradient-bg {
            padding: 1rem;
        }
        
        .window-slide-in {
            animation-duration: 0.5s;
        }
    }
    </style>
    """
    
    st.markdown(theme_css, unsafe_allow_html=True)

def get_theme_colors() -> Dict[str, str]:
    """Get the current theme color palette"""
    return {
        'indigo_primary': '#4B0082',
        'indigo_secondary': '#6366f1',
        'steel_primary': '#4682B4',
        'steel_secondary': '#5a9fd4',
        'void_black': '#0a0a0a',
        'void_dark': '#1a1a1a',
        'void_medium': '#2a2a2a',
        'steel_light': '#b0c4de',
        'text_primary': '#e0e0e0',
        'text_secondary': '#a0a0a0',
        'accent_success': '#00ff9d',
        'accent_warning': '#ffa500',
        'accent_danger': '#ff0055'
    }

def create_gradient_background(direction: str = "135deg", 
                             start_color: str = None, 
                             end_color: str = None) -> str:
    """Create a gradient background string"""
    if start_color is None:
        start_color = "#4B0082"
    if end_color is None:
        end_color = "#4682B4"
    
    return f"background: linear-gradient({direction}, {start_color} 0%, {end_color} 100%);"

def animate_element(element_type: str, animation_name: str = "chess-pulse") -> str:
    """Generate CSS for animated elements"""
    animations = {
        "chess-pulse": "animation: chessPieceMove 3s ease-in-out infinite;",
        "gentle-breathe": "animation: gentleBreathe 4s ease-in-out infinite;",
        "shield-pulse": "animation: pulseShield 2s ease-in-out infinite;",
        "slide-in": "animation: slideInFromRight 0.8s cubic-bezier(0.4, 0, 0.2, 1);"
    }
    
    base_style = "transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);"
    animation_style = animations.get(animation_name, "")
    
    return f"{base_style}{animation_style}"

def create_status_indicator(status: str, size: str = "medium") -> str:
    """Create a styled status indicator"""
    size_styles = {
        "small": "width: 12px; height: 12px;",
        "medium": "width: 16px; height: 16px;",
        "large": "width: 24px; height: 24px;"
    }
    
    status_colors = {
        "safe": "background: var(--accent-success);",
        "warning": "background: var(--accent-warning);",
        "danger": "background: var(--accent-danger);",
        "idle": "background: var(--text-secondary);",
        "active": "background: var(--steel-primary);"
    }
    
    size_style = size_styles.get(size, size_styles["medium"])
    color_style = status_colors.get(status, status_colors["idle"])
    
    return f"""
    <div style="
        {size_style}
        {color_style}
        border-radius: 50%;
        display: inline-block;
        margin-right: 8px;
        animation: gentleBreathe 3s ease-in-out infinite;
    "></div>
    """

def create_metric_card(title: str, value: str, subtitle: str = None, 
                      trend: str = None) -> str:
    """Create a styled metric card"""
    trend_icon = ""
    if trend == "up":
        trend_icon = "📈"
    elif trend == "down":
        trend_icon = "📉"
    elif trend == "neutral":
        trend_icon = "➡️"
    
    subtitle_html = f"<div style='font-size: 0.875rem; color: var(--text-secondary);'>{subtitle}</div>" if subtitle else ""
    trend_html = f"<div style='font-size: 1.2rem; margin-top: 0.5rem;'>{trend_icon}</div>" if trend_icon else ""
    
    return f"""
    <div class="metric-card">
        <div style='font-size: 0.875rem; color: var(--text-secondary); margin-bottom: 0.5rem;'>{title}</div>
        <div style='font-size: 2rem; font-weight: bold; color: var(--steel-light);'>{value}</div>
        {subtitle_html}
        {trend_html}
    </div>
    """

def create_xp_bar(tool_name: str, current_xp: int, max_xp: int) -> str:
    """Create an XP progress bar for tools"""
    percentage = min((current_xp / max_xp) * 100, 100) if max_xp > 0 else 0
    
    return f"""
    <div style='margin: 0.5rem 0;'>
        <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.25rem;'>
            <span style='font-size: 0.875rem; color: var(--text-primary);'>{tool_name.title()}</span>
            <span style='font-size: 0.75rem; color: var(--text-secondary);'>{current_xp}/{max_xp} XP</span>
        </div>
        <div class="xp-bar">
            <div class="xp-fill" style="width: {percentage}%;"></div>
        </div>
    </div>
    """

def apply_component_styling(component_class: str, custom_styles: Dict[str, str] = None) -> str:
    """Apply custom styling to a component"""
    base_classes = "steel-gradient-bg"
    
    if custom_styles:
        style_string = "; ".join([f"{k}: {v}" for k, v in custom_styles.items()])
        return f'<div class="{component_class} {base_classes}" style="{style_string}">'
    else:
        return f'<div class="{component_class} {base_classes}">'

def inject_hover_effect(target_selector: str, 
                       transform: str = "translateY(-2px)", 
                       shadow: str = "0 8px 25px rgba(75, 0, 130, 0.3)") -> str:
    """Create CSS for hover effects with chess piece-like precision"""
    css = f"""
    <style>
    {target_selector} {{
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }}
    
    {target_selector}:hover {{
        transform: {transform};
        box-shadow: {shadow};
    }}
    </style>
    """
    return css
