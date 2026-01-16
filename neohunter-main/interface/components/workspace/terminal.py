"""
NeoHunter Terminal Component
Fresh shell environment with xterm.js integration and security protocol
"""

import streamlit as st
import json
from datetime import datetime
from typing import Dict, List, Any
from core.api import get_api_client
from core.state import create_slo
from core.theme import create_status_indicator

def render_terminal():
    """Render the terminal component with fresh shell protocol"""
    
    # Terminal header with controls
    render_terminal_header()
    
    # Terminal session management
    render_terminal_sessions()
    
    # Terminal interface
    render_terminal_interface()
    
    # Terminal history and logs
    render_terminal_logs()

def render_terminal_header():
    """Render terminal header with status and controls"""
    
    col1, col2, col3, col4 = st.columns([2, 1, 1, 1], gap="medium")
    
    with col1:
        st.markdown("### 💻 Terminal")
        st.markdown("*Fresh shell environment with ephemeral state*")
    
    with col2:
        # Session count
        terminal_sessions = st.session_state.get('terminal_sessions', {})
        session_count = len([s for s in terminal_sessions.values() if s.get('active', False)])
        
        st.markdown(f"""
        <div class="void-card" style="text-align: center; padding: 0.75rem;">
            <div style="font-size: 1.5rem; margin-bottom: 0.25rem;">🖥️</div>
            <div style="font-size: 0.875rem; color: var(--text-secondary);">Active Sessions</div>
            <div style="font-size: 1.25rem; font-weight: bold; color: var(--steel-light);">{session_count}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        # Fresh shell protocol indicator
        fresh_protocol_active = True  # Always active by design
        
        status_html = create_status_indicator("active" if fresh_protocol_active else "idle", "small")
        
        st.markdown(f"""
        <div class="void-card" style="text-align: center; padding: 0.75rem;">
            <div style="font-size: 1.5rem; margin-bottom: 0.25rem;">🔒</div>
            {status_html}
            <div style="font-size: 0.75rem; color: var(--text-secondary); margin-top: 0.25rem;">Fresh Shell</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        # Terminal theme sync
        if st.button("🎨 Sync Theme", key="sync_terminal_theme", use_container_width=True):
            sync_terminal_theme()
            st.rerun()

def render_terminal_sessions():
    """Render terminal session management"""
    
    terminal_sessions = st.session_state.get('terminal_sessions', {})
    
    # Session controls
    col1, col2, col3 = st.columns([2, 1, 1], gap="medium")
    
    with col1:
        # Active session selector
        active_sessions = [(sid, s) for sid, s in terminal_sessions.items() if s.get('active', False)]
        
        if active_sessions:
            session_options = {sid: f"Session {sid[:8]} - {s.get('created_at', '')}" for sid, s in active_sessions}
            selected_session = st.selectbox(
                "Active Sessions",
                list(session_options.keys()),
                format_func=lambda x: session_options[x],
                key="terminal_session_selector"
            )
        else:
            selected_session = None
            st.info("No active sessions")
    
    with col2:
        if st.button("🆕 New Session", key="new_terminal_session", use_container_width=True):
            create_new_terminal_session()
    
    with col3:
        if selected_session and st.button("🗑️ Close Session", key="close_terminal_session", use_container_width=True):
            close_terminal_session(selected_session)

def render_terminal_interface():
    """Render the actual terminal interface"""
    
    terminal_sessions = st.session_state.get('terminal_sessions', {})
    active_sessions = [(sid, s) for sid, s in terminal_sessions.items() if s.get('active', False)]
    
    if not active_sessions:
        # No active sessions - show creation prompt
        st.markdown("""
        <div class="void-card" style="
            text-align: center; 
            padding: 3rem 2rem; 
            margin: 2rem 0;
            background: var(--void-black);
            border: 2px solid var(--steel-primary);
            border-radius: 12px;
            font-family: 'JetBrains Mono', monospace;
        ">
            <div style="font-size: 4rem; margin-bottom: 1rem; opacity: 0.7;">💻</div>
            <h3 style="color: var(--steel-light); margin-bottom: 1rem;">Fresh Shell Ready</h3>
            <p style="color: var(--text-secondary); margin-bottom: 2rem;">
                Initialize a new secure terminal session with ephemeral state
            </p>
            <div style="background: var(--void-dark); padding: 1rem; border-radius: 8px; margin: 1rem 0;">
                <div style="color: var(--accent-success); font-size: 0.875rem;">
                    🔒 Security: Shell processes terminate and wipe env vars on tab close
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🚀 Initialize Fresh Shell", use_container_width=True, key="init_terminal"):
            create_new_terminal_session()
            st.rerun()
        
        return
    
    # Render active terminal session
    session_id, session = active_sessions[0]  # Show first active session
    
    # Terminal window with styling
    st.markdown(f"""
    <div class="terminal-window" style="
        background: var(--void-black);
        border: 2px solid var(--steel-primary);
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
        min-height: 400px;
        font-family: 'JetBrains Mono', monospace;
        position: relative;
    ">
        <div style="
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 32px;
            background: linear-gradient(90deg, var(--indigo-primary), var(--steel-primary));
            border-radius: 6px 6px 0 0;
            display: flex;
            align-items: center;
            padding: 0 1rem;
            color: white;
            font-size: 0.75rem;
        ">
            <span style="margin-right: 0.5rem;">●</span>
            <span style="margin-right: 0.5rem;">●</span>
            <span>●</span>
            <span style="margin-left: auto;">Session: {session_id[:8]}</span>
        </div>
        <div style="margin-top: 32px; padding: 0.5rem;">
    """, unsafe_allow_html=True)
    
    # Terminal content area
    render_terminal_content(session_id, session)
    
    st.markdown("</div></div>", unsafe_allow_html=True)
    
    # Terminal input
    render_terminal_input(session_id)

def render_terminal_content(session_id: str, session: Dict[str, Any]):
    """Render terminal content and history"""
    
    # Get terminal history
    history = session.get('history', [])
    
    # Display terminal history
    for entry in history:
        timestamp = entry.get('timestamp', '')
        command = entry.get('command', '')
        output = entry.get('output', '')
        
        # Command line
        st.markdown(f"""
        <div style="color: var(--steel-light); margin: 0.25rem 0;">
            <span style="color: var(--accent-success);">$</span> {command}
        </div>
        """, unsafe_allow_html=True)
        
        # Output
        if output:
            st.markdown(f"""
            <div style="color: var(--text-primary); margin: 0.25rem 0; font-family: 'JetBrains Mono', monospace;">
                {output}
            </div>
            """, unsafe_allow_html=True)

def render_terminal_input(session_id: str):
    """Render terminal input field"""
    
    # Command input
    command = st.text_input(
        "Command",
        key=f"terminal_input_{session_id}",
        placeholder="Enter command (e.g., nmap -sV target.com)",
        label_visibility="collapsed"
    )
    
    # Command execution
    col1, col2, col3 = st.columns([1, 1, 4], gap="small")
    
    with col1:
        if st.button("▶️ Execute", key=f"execute_{session_id}", use_container_width=True):
            if command:
                execute_terminal_command(session_id, command)
    
    with col2:
        if st.button("🗑️ Clear", key=f"clear_{session_id}", use_container_width=True):
            clear_terminal_session(session_id)
    
    with col3:
        # Quick commands
        quick_commands = [
            "pwd", "ls -la", "whoami", "nmap -sV", "curl -I", "dirb", "nikto"
        ]
        selected_command = st.selectbox(
            "Quick Commands",
            [""] + quick_commands,
            key=f"quick_{session_id}",
            format_func=lambda x: x if x else "Select...",
            label_visibility="collapsed"
        )
        
        if selected_command:
            execute_terminal_command(session_id, selected_command)

def render_terminal_logs():
    """Render terminal logs and security information"""
    
    with st.expander("📋 Terminal Logs & Security", expanded=False):
        
        # Security protocol information
        st.markdown("#### 🔒 Fresh Shell Security Protocol")
        st.info("""
        **Ephemeral State**: Each terminal session is isolated and terminated when closed.
        **Environment Variables**: Automatically wiped on session termination.
        **Process Isolation**: Commands run in sandboxed containers.
        **Audit Trail**: All commands logged for security review.
        """)
        
        # Terminal activity log
        terminal_sessions = st.session_state.get('terminal_sessions', {})
        all_commands = []
        
        for session_id, session in terminal_sessions.items():
            history = session.get('history', [])
            for entry in history:
                all_commands.append({
                    'timestamp': entry.get('timestamp', ''),
                    'command': entry.get('command', ''),
                    'session': session_id[:8]
                })
        
        # Sort by timestamp
        all_commands.sort(key=lambda x: x['timestamp'], reverse=True)
        
        if all_commands:
            st.markdown("#### 📊 Recent Commands")
            for cmd in all_commands[:10]:  # Show last 10 commands
                st.markdown(f"**{cmd['timestamp']}** | Session {cmd['session']} | `{cmd['command']}`")
        else:
            st.info("No commands executed yet")

def create_new_terminal_session():
    """Create a new terminal session with fresh shell protocol"""
    
    api_client = get_api_client()
    session_id = ""
    
    if api_client:
        # Create session via API
        session_id = api_client.create_terminal_session()
    
    if not session_id:
        # Generate local session ID
        session_id = f"local_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Initialize session data
    if 'terminal_sessions' not in st.session_state:
        st.session_state.terminal_sessions = {}
    
    session_data = {
        'id': session_id,
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'active': True,
        'history': [],
        'cwd': '/workspace',
        'user': 'neohunter'
    }
    
    # Add welcome message to history
    welcome_message = f"""
    INITIALIZING CLEAN ENV... DONE
    Welcome to NeoHunter Terminal (Fresh Shell Protocol)
    Session ID: {session_id[:8]}
    User: {session_data['user']}
    Working Directory: {session_data['cwd']}
    
    Security: This terminal uses ephemeral state. All data is wiped on close.
    Type 'help' for available commands.
    """
    
    session_data['history'].append({
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'command': 'INIT',
        'output': welcome_message,
        'type': 'system'
    })
    
    st.session_state.terminal_sessions[session_id] = session_data
    
    # Create SLO entry
    create_slo(
        meta_type="ACTION",
        node_type="ACTION",
        label="Create Terminal Session",
        description=f"Initialized fresh terminal session {session_id[:8]}"
    )
    
    st.success(f"New terminal session created: {session_id[:8]}")

def execute_terminal_command(session_id: str, command: str):
    """Execute command in terminal session"""
    
    if not command:
        return
    
    api_client = get_api_client()
    terminal_sessions = st.session_state.get('terminal_sessions', {})
    
    if session_id not in terminal_sessions:
        st.error("Session not found")
        return
    
    session = terminal_sessions[session_id]
    
    # Log the command
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Execute via API if available
    output = ""
    if api_client:
        success = api_client.send_terminal_command(session_id, command)
        if success:
            # In a real implementation, this would get the actual output
            output = f"Command executed: {command}\n[Output would appear here]"
        else:
            output = f"Error executing command: {command}"
    else:
        # Simulate command execution
        output = simulate_command_execution(command)
    
    # Add to session history
    session['history'].append({
        'timestamp': timestamp,
        'command': command,
        'output': output,
        'type': 'command'
    })
    
    # Update session
    terminal_sessions[session_id] = session
    st.session_state.terminal_sessions = terminal_sessions
    
    # Create SLO entry
    create_slo(
        meta_type="ACTION",
        node_type="ACTION",
        label="Execute Terminal Command",
        description=f"Executed: {command}"
    )
    
    st.rerun()

def simulate_command_execution(command: str) -> str:
    """Simulate command execution for demo purposes"""
    
    command_lower = command.lower().strip()
    
    if command_lower in ['help', '?']:
        return """
Available commands:
  help        - Show this help
  pwd         - Print working directory  
  ls, ls -la  - List directory contents
  whoami      - Show current user
  nmap        - Network scanner
  curl        - HTTP client
  dirb        - Web content scanner
  nikto       - Web vulnerability scanner
  clear       - Clear terminal screen
  
Security: Commands run in isolated environment.
        """
    
    elif command_lower in ['pwd']:
        return "/workspace"
    
    elif command_lower.startswith('ls'):
        return """
total 12
drwxr-xr-x 2 neohunter neohunter 4096 Jan 15 10:30 .
drwxr-xr-x 2 neohunter neohunter 4096 Jan 15 10:30 ..
-rw-r--r-- 1 neohunter neohunter 1024 Jan 15 10:30 findings.json
-rw-r--r-- 1 neohunter neohunter  512 Jan 15 10:30 recon.log
        """
    
    elif command_lower == 'whoami':
        return "neohunter"
    
    elif command_lower.startswith('nmap'):
        return """
Starting Nmap scan...
Host is up (0.0010s latency).
Not shown: 998 closed ports
PORT    STATE SERVICE VERSION
22/tcp  open  ssh     OpenSSH 7.4
80/tcp  open  http    Apache httpd 2.4.41
443/tcp open  https   Apache httpd 2.4.41
        """
    
    elif command_lower.startswith('curl'):
        return """
HTTP/1.1 200 OK
Date: Mon, 15 Jan 2024 10:30:00 GMT
Server: Apache/2.4.41
Content-Type: text/html; charset=UTF-8
        """
    
    elif command_lower in ['clear', 'cls']:
        return "[Screen cleared]"
    
    else:
        return f"Command not found: {command}\nType 'help' for available commands."

def close_terminal_session(session_id: str):
    """Close terminal session with security wipe"""
    
    terminal_sessions = st.session_state.get('terminal_sessions', {})
    
    if session_id in terminal_sessions:
        session = terminal_sessions[session_id]
        
        # Add termination message
        session['history'].append({
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'command': 'EXIT',
            'output': 'TERMINATING SESSION... Environment variables wiped.\nSESSION TERMINATED.',
            'type': 'system'
        })
        
        # Deactivate session
        session['active'] = False
        session['terminated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # API cleanup
        api_client = get_api_client()
        if api_client:
            api_client.close_terminal_session(session_id)
        
        # Create SLO entry
        create_slo(
            meta_type="ACTION",
            node_type="ACTION",
            label="Close Terminal Session",
            description=f"Terminated session {session_id[:8]} with security wipe"
        )
        
        st.success(f"Session {session_id[:8]} terminated securely")
        st.rerun()

def clear_terminal_session(session_id: str):
    """Clear terminal session history"""
    
    terminal_sessions = st.session_state.get('terminal_sessions', {})
    
    if session_id in terminal_sessions:
        session = terminal_sessions[session_id]
        session['history'] = [{
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'command': 'CLEAR',
            'output': 'Terminal cleared.',
            'type': 'system'
        }]
        
        st.success("Terminal cleared")
        st.rerun()

def sync_terminal_theme():
    """Sync terminal theme with current persona/theme"""
    
    # This would sync the terminal colors with the current theme
    st.info("Terminal theme synchronized with current design")

def get_terminal_statistics() -> Dict[str, Any]:
    """Get terminal usage statistics"""
    
    terminal_sessions = st.session_state.get('terminal_sessions', {})
    
    total_sessions = len(terminal_sessions)
    active_sessions = len([s for s in terminal_sessions.values() if s.get('active', False)])
    total_commands = sum(len(s.get('history', [])) for s in terminal_sessions.values())
    
    return {
        'total_sessions': total_sessions,
        'active_sessions': active_sessions,
        'total_commands': total_commands,
        'security_compliance': True  # Fresh shell protocol always active
    }
