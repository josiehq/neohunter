#!/usr/bin/env python3
"""
NeoHunter GUI Demo Script
Demonstrates the interface with sample data for testing and development
"""

import streamlit as st
import sys
import os
from pathlib import Path

# Add interface modules to path
sys.path.append(str(Path(__file__).parent))

def main():
    """Demo application with sample data"""
    
    # Set page config
    st.set_page_config(
        page_title="NeoHunter GUI Demo",
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Demo data setup
    setup_demo_data()
    
    # Main demo interface
    st.title("🎯 NeoHunter GUI Demo")
    st.markdown("*Indigo Gradient Steel Theme - Chess Piece-like Animations*")
    
    # Demo controls
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Refresh Demo Data", use_container_width=True):
            setup_demo_data()
            st.rerun()
    
    with col2:
        if st.button("🧹 Clear All Data", use_container_width=True):
            clear_demo_data()
            st.rerun()
    
    with col3:
        if st.button("📊 Generate Report", use_container_width=True):
            st.info("Demo report feature coming soon")
    
    st.markdown("---")
    
    # Import and run the main interface
    try:
        from main import main as run_main_interface
        run_main_interface()
    except ImportError as e:
        st.error(f"Import error: {e}")
        st.info("Please ensure all interface modules are available")
        
        # Fallback demo interface
        render_fallback_demo()

def setup_demo_data():
    """Set up demo data for testing the interface"""
    
    from core.state import initialize_session_state
    
    # Initialize session state
    initialize_session_state()
    
    # Add sample bounties
    sample_bounties = [
        {
            'id': 'bounty_1',
            'title': 'E-commerce Platform Security Review',
            'platform': 'hackerone',
            'reward': 2500,
            'difficulty': 'Medium',
            'scope': ['*.shop.example.com', 'api.shop.example.com'],
            'description': 'Full security assessment of e-commerce platform'
        },
        {
            'id': 'bounty_2',
            'title': 'Banking API Vulnerability Research',
            'platform': 'bugcrowd',
            'reward': 5000,
            'difficulty': 'Hard',
            'scope': ['*.bank.example.com'],
            'description': 'Comprehensive API security testing'
        },
        {
            'id': 'bounty_3',
            'title': 'Social Media Mobile App Audit',
            'platform': 'intigriti',
            'reward': 1200,
            'difficulty': 'Easy',
            'scope': ['*.social.example.com'],
            'description': 'Mobile application security assessment'
        }
    ]
    
    st.session_state.bounty_inbox = sample_bounties
    
    # Add sample active scans
    sample_active_scans = [
        {
            'title': 'Shop.example.com Reconnaissance',
            'target': 'shop.example.com',
            'platform': 'hackerone',
            'cognitive_mode': 'RECON',
            'status': 'scanning',
            'progress': 65,
            'reward': 2500,
            'start_time': '2024-01-15T09:30:00Z',
            'findings': [
                {
                    'title': 'Open Port 443',
                    'severity': 'Low',
                    'description': 'SSL certificate analysis revealed weak cipher suites'
                }
            ]
        },
        {
            'title': 'Banking API Analysis',
            'target': 'api.bank.example.com',
            'platform': 'bugcrowd',
            'cognitive_mode': 'ANALYSIS',
            'status': 'analyzing',
            'progress': 30,
            'reward': 5000,
            'start_time': '2024-01-15T10:15:00Z',
            'findings': []
        }
    ]
    
    st.session_state.active_scans = sample_active_scans
    
    # Add sample findings
    sample_findings = [
        {
            'title': 'SQL Injection in Login Form',
            'target': 'shop.example.com',
            'platform': 'hackerone',
            'severity': 'High',
            'reward': 2500,
            'status': 'completed',
            'start_time': '2024-01-14T14:20:00Z',
            'findings': [
                {
                    'title': 'SQL Injection',
                    'severity': 'High',
                    'description': 'User input not properly sanitized in login form'
                }
            ]
        }
    ]
    
    st.session_state.findings = sample_findings
    
    # Add sample SLO data
    sample_slo_nodes = [
        {
            'id': 'node_1',
            'type': 'OBSERVATION',
            'label': 'Initial Port Scan',
            'description': 'Discovered open ports on target',
            'x': 100, 'y': 100,
            'timestamp': '2024-01-15T09:30:00Z'
        },
        {
            'id': 'node_2',
            'type': 'HYPOTHESIS',
            'label': 'Web Service Analysis',
            'description': 'Web service may have vulnerabilities',
            'x': 300, 'y': 100,
            'timestamp': '2024-01-15T09:35:00Z'
        },
        {
            'id': 'node_3',
            'type': 'ACTION',
            'label': 'SQL Injection Test',
            'description': 'Testing for SQL injection vulnerabilities',
            'x': 500, 'y': 100,
            'timestamp': '2024-01-15T09:40:00Z'
        }
    ]
    
    st.session_state.slo_canvas_data = {
        'nodes': sample_slo_nodes,
        'edges': [
            {'from': 'node_1', 'to': 'node_2', 'type': 'slo_flow'},
            {'from': 'node_2', 'to': 'node_3', 'type': 'slo_flow'}
        ],
        'current_path': ['node_1', 'node_2', 'node_3']
    }
    
    # Add sample chat history
    sample_chat = [
        {
            'role': 'user',
            'content': 'What vulnerabilities should I look for in an e-commerce platform?',
            'timestamp': '10:30:15',
            'persona': 'Roark'
        },
        {
            'role': 'assistant',
            'content': 'For e-commerce platforms, prioritize: 1) Payment processing vulnerabilities (PCI compliance), 2) SQL injection in product/search functionality, 3) Authentication bypasses, 4) Cross-site scripting in user reviews, 5) Business logic flaws in pricing/discount systems. Begin with passive reconnaissance of the technology stack.',
            'timestamp': '10:30:16',
            'persona': 'Roark'
        }
    ]
    
    st.session_state.chat_history = sample_chat
    
    # Add sample XP tracking
    st.session_state.xp_tracking = {
        'burp_suite': 45,
        'ghidra': 20,
        'nuclei': 35,
        'custom_tools': 15,
        'total_xp': 115
    }
    
    # Add sample achievements
    st.session_state.achievements = [
        {
            'tool': 'burp_suite',
            'level': 'Apprentice',
            'xp_required': 25,
            'timestamp': '2024-01-15T08:30:00Z'
        }
    ]
    
    # Add sample tool mastery
    st.session_state.tool_mastery = {
        'burp_suite': 'Apprentice',
        'ghidra': 'Novice',
        'nuclei': 'Novice'
    }
    
    # Set MCP tool status
    st.session_state.mcp_tools = {
        'burp_suite': {'status': 'connected', 'last_ping': '2024-01-15T10:45:00Z'},
        'ghidra': {'status': 'disconnected', 'last_ping': None},
        'nuclei': {'status': 'connected', 'last_ping': '2024-01-15T10:44:00Z'},
        'browser_use': {'status': 'connected', 'last_ping': '2024-01-15T10:45:00Z'}
    }
    
    # Set resource monitoring
    st.session_state.resource_monitor = {
        'goroutines': 12,
        'memory_mb': 2048,
        'token_usage': 15420,
        'session_cost': 12.45
    }
    
    # Set hunter status
    st.session_state.hunter_status = 'hunting'
    st.session_state.hunter_stats = {
        'jobs_parsed': 42,
        'applications_sent': 3,
        'ignored_scope': 15,
        'last_update': '2024-01-15T10:45:00Z'
    }
    
    # Set demo mode flag
    st.session_state.demo_mode = True

def clear_demo_data():
    """Clear all demo data"""
    
    # Clear session state
    keys_to_clear = [
        'bounty_inbox', 'active_scans', 'findings', 'slo_canvas_data',
        'chat_history', 'xp_tracking', 'achievements', 'tool_mastery',
        'mcp_tools', 'resource_monitor', 'hunter_status', 'hunter_stats'
    ]
    
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]
    
    # Reinitialize session state
    from core.state import initialize_session_state
    initialize_session_state()

def render_fallback_demo():
    """Render fallback demo interface if main interface fails to load"""
    
    st.markdown("## 🎯 NeoHunter GUI Demo Interface")
    
    # Demo sections
    sections = [
        {"title": "🎯 Bounty Inbox", "icon": "📋", "content": get_demo_bounty_content()},
        {"title": "🔧 MCP Tool Rack", "icon": "🛠️", "content": get_demo_tool_content()},
        {"title": "💻 Terminal", "icon": "💻", "content": get_demo_terminal_content()},
        {"title": "🎨 Logic Canvas", "icon": "🎨", "content": get_demo_canvas_content()},
        {"title": "💬 Chat Interface", "icon": "💬", "content": get_demo_chat_content()}
    ]
    
    for section in sections:
        with st.expander(f"{section['icon']} {section['title']}", expanded=True):
            st.markdown(section['content'])

def get_demo_bounty_content():
    """Get demo content for bounty inbox"""
    return """
    ### 📋 Sample Bounties
    
    **E-commerce Platform Security Review** 🟢 HackerOne
    - Reward: $2,500 | Difficulty: Medium
    - Scope: `*.shop.example.com`, `api.shop.example.com`
    
    **Banking API Vulnerability Research** 🔴 Bugcrowd  
    - Reward: $5,000 | Difficulty: Hard
    - Scope: `*.bank.example.com`
    
    **Social Media Mobile App Audit** 🔵 Intigriti
    - Reward: $1,200 | Difficulty: Easy  
    - Scope: `*.social.example.com`
    """

def get_demo_tool_content():
    """Get demo content for MCP tools"""
    return """
    ### 🔧 MCP Tool Status
    
    **Burp Suite** 🛡️ - Connected (45 XP - Apprentice)
    - Status: Active | Last Ping: 2 minutes ago
    
    **Ghidra** 🔍 - Disconnected (20 XP - Novice)
    - Status: Inactive | Last Ping: Never
    
    **Nuclei** ⚡ - Connected (35 XP - Novice)  
    - Status: Active | Last Ping: 1 minute ago
    
    **Browser Use** 🌐 - Connected (15 XP - Novice)
    - Status: Active | Last Ping: 30 seconds ago
    """

def get_demo_terminal_content():
    """Get demo content for terminal"""
    return """
    ### 💻 Fresh Shell Terminal
    
    ```
    INITIALIZING CLEAN ENV... DONE
    Welcome to NeoHunter Terminal (Fresh Shell Protocol)
    Session ID: demo_202401
    User: neohunter
    Working Directory: /workspace
    
    Security: This terminal uses ephemeral state. All data is wiped on close.
    Type 'help' for available commands.
    
    $ nmap -sV shop.example.com
    Starting Nmap scan...
    Host is up (0.0010s latency).
    PORT    STATE SERVICE VERSION
    22/tcp  open  ssh     OpenSSH 7.4
    80/tcp  open  http    Apache httpd 2.4.41
    443/tcp open  https   Apache httpd 2.4.41
    ```
    """

def get_demo_canvas_content():
    """Get demo content for logic canvas"""
    return """
    ### 🎨 SLO Decision Tree
    
    **Current Nodes: 3**
    
    1. **👁️ Initial Port Scan** (OBSERVATION)
       - Discovered open ports on target
       - Timestamp: 09:30:00
    
    2. **💡 Web Service Analysis** (HYPOTHESIS)  
       - Web service may have vulnerabilities
       - Timestamp: 09:35:00
    
    3. **⚙️ SQL Injection Test** (ACTION)
       - Testing for SQL injection vulnerabilities
       - Timestamp: 09:40:00
    
    *Real-time visualization with chess piece-like animations*
    """

def get_demo_chat_content():
    """Get demo content for chat interface"""
    return """
    ### 💬 Chat with Roark (Architectural Precision)
    
    **You:** What vulnerabilities should I look for in an e-commerce platform?
    
    **Roark:** For e-commerce platforms, prioritize:
    
    1. **Payment processing vulnerabilities** (PCI compliance)
    2. **SQL injection** in product/search functionality  
    3. **Authentication bypasses**
    4. **Cross-site scripting** in user reviews
    5. **Business logic flaws** in pricing/discount systems
    
    Begin with passive reconnaissance of the technology stack. My systematic approach will ensure we miss no critical details.
    """

if __name__ == "__main__":
    main()
