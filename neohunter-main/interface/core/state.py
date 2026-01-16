"""
NeoHunter Core State Management
Handles session state, memory architecture, and gamification logic
"""

import streamlit as st
import uuid
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from pathlib import Path

def initialize_session_state():
    """Initialize all session state variables for NeoHunter"""
    
    # Core application state
    if 'session_id' not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    
    if 'turn_id' not in st.session_state:
        st.session_state.turn_id = 0
    
    if 'persona' not in st.session_state:
        st.session_state.persona = "Roark"  # Default persona
    
    if 'cognitive_mode' not in st.session_state:
        st.session_state.cognitive_mode = "RECON"  # Default mode
    
    if 'api_connected' not in st.session_state:
        st.session_state.api_connected = False
    
    # Memory architecture
    if 'slo_history' not in st.session_state:
        st.session_state.slo_history = []
    
    if 'session_templates' not in st.session_state:
        st.session_state.session_templates = []
    
    if 'active_memories' not in st.session_state:
        st.session_state.active_memories = []
    
    # Active session data
    if 'current_target' not in st.session_state:
        st.session_state.current_target = None
    
    if 'active_scans' not in st.session_state:
        st.session_state.active_scans = []
    
    if 'findings' not in st.session_state:
        st.session_state.findings = []
    
    # Hunter's Pulse (Browser Subprocess)
    if 'hunter_status' not in st.session_state:
        st.session_state.hunter_status = "idle"  # idle, hunting, processing, locked
    
    if 'hunter_stats' not in st.session_state:
        st.session_state.hunter_stats = {
            'jobs_parsed': 0,
            'applications_sent': 0,
            'ignored_scope': 0,
            'last_update': datetime.now().isoformat()
        }
    
    # Bounty Inbox
    if 'bounty_inbox' not in st.session_state:
        st.session_state.bounty_inbox = []
    
    if 'bounty_filters' not in st.session_state:
        st.session_state.bounty_filters = {
            'min_bounty': 0,
            'platforms': ['hackerone', 'bugcrowd', 'intigriti'],
            'difficulty': 'any',
            'asset_types': ['web', 'api', 'mobile']
        }
    
    # Gamification system
    if 'xp_tracking' not in st.session_state:
        st.session_state.xp_tracking = {
            'burp_suite': 0,
            'ghidra': 0,
            'nuclei': 0,
            'custom_tools': 0,
            'total_xp': 0
        }
    
    if 'achievements' not in st.session_state:
        st.session_state.achievements = []
    
    if 'tool_mastery' not in st.session_state:
        st.session_state.tool_mastery = {}
    
    # MCP Tools status
    if 'mcp_tools' not in st.session_state:
        st.session_state.mcp_tools = {
            'burp_suite': {'status': 'disconnected', 'last_ping': None},
            'ghidra': {'status': 'disconnected', 'last_ping': None},
            'nuclei': {'status': 'disconnected', 'last_ping': None},
            'browser_use': {'status': 'disconnected', 'last_ping': None}
        }
    
    # Resource monitoring
    if 'resource_monitor' not in st.session_state:
        st.session_state.resource_monitor = {
            'goroutines': 0,
            'memory_mb': 0,
            'token_usage': 0,
            'session_cost': 0.0
        }
    
    # Pomodoro timer
    if 'pomodoro_active' not in st.session_state:
        st.session_state.pomodoro_active = False
    
    if 'pomodoro_duration' not in st.session_state:
        st.session_state.pomodoro_duration = 60  # minutes
    
    if 'pomodoro_end_time' not in st.session_state:
        st.session_state.pomodoro_end_time = None
    
    # Safety and scope
    if 'scope_guardian' not in st.session_state:
        st.session_state.scope_guardian = {
            'current_scope': [],
            'safety_level': 'safe',  # safe, warning, danger
            'kill_switch_active': False
        }
    
    # OCR and monitoring
    if 'ocr_active' not in st.session_state:
        st.session_state.ocr_active = False
    
    # Terminal state
    if 'terminal_sessions' not in st.session_state:
        st.session_state.terminal_sessions = {}
    
    # Canvas/SLO visualization
    if 'slo_canvas_data' not in st.session_state:
        st.session_state.slo_canvas_data = {
            'nodes': [],
            'edges': [],
            'current_path': []
        }
    
    # Chat and dialogue
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    if 'blank_chat_mode' not in st.session_state:
        st.session_state.blank_chat_mode = False
    
    # File browser
    if 'current_directory' not in st.session_state:
        st.session_state.current_directory = str(Path.cwd())
    
    # Configuration
    if 'user_config' not in st.session_state:
        st.session_state.user_config = {
            'theme': 'indigo_steel',
            'animations_enabled': True,
            'novice_mode': False,
            'notifications_enabled': True
        }

def update_turn_id():
    """Increment the turn ID for SLO tracking"""
    if 'turn_id' in st.session_state:
        st.session_state.turn_id += 1

def create_slo(meta_type: str, node_type: str, label: str, description: str, 
               cognitive_mode: str = None, persona: str = None) -> Dict[str, Any]:
    """Create a Standardized Logic Object (SLO)"""
    
    if cognitive_mode is None:
        cognitive_mode = st.session_state.get('cognitive_mode', 'RECON')
    
    if persona is None:
        persona = st.session_state.get('persona', 'Roark')
    
    slo = {
        "meta": {
            "session_id": st.session_state.get('session_id', ''),
            "turn_id": st.session_state.get('turn_id', 0),
            "timestamp": datetime.now().isoformat(),
            "persona": persona,
            "cognitive_mode": cognitive_mode
        },
        "node": {
            "type": node_type,
            "label": label,
            "description": description
        },
        "logic_trace": {
            "premise": [],
            "reasoning": "",
            "confidence_score": 0.5
        },
        "kinetic_intent": {
            "tool": "",
            "args": {},
            "safety_risk": "LOW"
        },
        "state_control": {
            "halt_on_failure": False,
            "requires_user_approval": False,
            "stop_and_escalate": False
        }
    }
    
    # Add to history
    if 'slo_history' in st.session_state:
        st.session_state.slo_history.append(slo)
        update_turn_id()
    
    return slo

def add_xp(tool_name: str, amount: int):
    """Add XP to a specific tool"""
    if 'xp_tracking' in st.session_state:
        if tool_name not in st.session_state.xp_tracking:
            st.session_state.xp_tracking[tool_name] = 0
        
        st.session_state.xp_tracking[tool_name] += amount
        
        # Update total XP
        total_xp = sum(st.session_state.xp_tracking.values())
        st.session_state.xp_tracking['total_xp'] = total_xp
        
        # Check for level up or achievements
        check_tool_mastery(tool_name, st.session_state.xp_tracking[tool_name])

def check_tool_mastery(tool_name: str, current_xp: int):
    """Check for tool mastery milestones"""
    mastery_levels = {
        10: "Novice",
        25: "Apprentice", 
        50: "Adept",
        100: "Expert",
        200: "Master",
        500: "Grandmaster"
    }
    
    if 'tool_mastery' not in st.session_state:
        st.session_state.tool_mastery = {}
    
    current_level = st.session_state.tool_mastery.get(tool_name, "None")
    
    for xp_threshold, level_name in sorted(mastery_levels.items()):
        if current_xp >= xp_threshold and current_level != level_name:
            st.session_state.tool_mastery[tool_name] = level_name
            
            # Add achievement
            achievement = {
                'tool': tool_name,
                'level': level_name,
                'xp_required': xp_threshold,
                'timestamp': datetime.now().isoformat()
            }
            st.session_state.achievements.append(achievement)
            
            # Show notification
            st.success(f"🏆 {tool_name.title()} mastered! Reached {level_name} level!")
            break

def save_session_template(name: str) -> str:
    """Save current session as a reusable template"""
    template_data = {
        'name': name,
        'session_id': st.session_state.get('session_id', ''),
        'persona': st.session_state.get('persona', 'Roark'),
        'cognitive_mode': st.session_state.get('cognitive_mode', 'RECON'),
        'bounty_filters': st.session_state.get('bounty_filters', {}),
        'user_config': st.session_state.get('user_config', {}),
        'created_at': datetime.now().isoformat(),
        'slo_history': st.session_state.get('slo_history', [])
    }
    
    template_id = str(uuid.uuid4())
    template_data['template_id'] = template_id
    
    if 'session_templates' not in st.session_state:
        st.session_state.session_templates = []
    
    st.session_state.session_templates.append(template_data)
    
    # Save to file
    templates_dir = Path("interface/assets/templates")
    templates_dir.mkdir(exist_ok=True)
    
    template_file = templates_dir / f"{template_id}.json"
    with open(template_file, 'w') as f:
        json.dump(template_data, f, indent=2)
    
    return template_id

def load_session_template(template_id: str):
    """Load a session template"""
    if 'session_templates' not in st.session_state:
        return False
    
    # Find template in memory
    template = None
    for t in st.session_state.session_templates:
        if t.get('template_id') == template_id:
            template = t
            break
    
    if not template:
        # Try loading from file
        template_file = Path(f"interface/assets/templates/{template_id}.json")
        if template_file.exists():
            with open(template_file, 'r') as f:
                template = json.load(f)
    
    if template:
        # Apply template settings
        st.session_state.persona = template.get('persona', 'Roark')
        st.session_state.cognitive_mode = template.get('cognitive_mode', 'RECON')
        st.session_state.bounty_filters = template.get('bounty_filters', {})
        st.session_state.user_config = template.get('user_config', {})
        
        # Add to active memories
        if 'active_memories' not in st.session_state:
            st.session_state.active_memories = []
        
        memory_entry = {
            'template_id': template_id,
            'name': template.get('name', 'Unnamed Session'),
            'loaded_at': datetime.now().isoformat()
        }
        st.session_state.active_memories.append(memory_entry)
        
        return True
    
    return False

def update_resource_monitor(goroutines: int = None, memory_mb: int = None, 
                          token_usage: int = None, session_cost: float = None):
    """Update resource monitoring data"""
    if 'resource_monitor' not in st.session_state:
        return
    
    if goroutines is not None:
        st.session_state.resource_monitor['goroutines'] = goroutines
    if memory_mb is not None:
        st.session_state.resource_monitor['memory_mb'] = memory_mb
    if token_usage is not None:
        st.session_state.resource_monitor['token_usage'] = token_usage
    if session_cost is not None:
        st.session_state.resource_monitor['session_cost'] = session_cost

def get_pomodoro_status() -> Dict[str, Any]:
    """Get current pomodoro timer status"""
    if not st.session_state.get('pomodoro_active', False):
        return {'active': False}
    
    end_time = st.session_state.get('pomodoro_end_time')
    if not end_time:
        return {'active': False}
    
    end_datetime = datetime.fromisoformat(end_time)
    remaining = end_datetime - datetime.now()
    
    if remaining.total_seconds() <= 0:
        # Timer completed
        st.session_state.pomodoro_active = False
        return {'active': False, 'completed': True}
    
    return {
        'active': True,
        'remaining_seconds': int(remaining.total_seconds()),
        'end_time': end_time
    }

def start_pomodoro(duration_minutes: int):
    """Start pomodoro timer"""
    end_time = datetime.now() + timedelta(minutes=duration_minutes)
    st.session_state.pomodoro_active = True
    st.session_state.pomodoro_duration = duration_minutes
    st.session_state.pomodoro_end_time = end_time.isoformat()

def stop_pomodoro():
    """Stop pomodoro timer"""
    st.session_state.pomodoro_active = False
    st.session_state.pomodoro_end_time = None
