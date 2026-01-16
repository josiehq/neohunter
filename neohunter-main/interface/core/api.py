"""
NeoHunter API Client
Handles communication with Go backend orchestrator
"""

import streamlit as st
import requests
import json
import websocket
import threading
import time
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
import uuid

class NeoHunterAPI:
    """API client for NeoHunter backend communication"""
    
    def __init__(self, base_url: str = "http://localhost:8080", ws_url: str = "ws://localhost:8080/ws"):
        self.base_url = base_url
        self.ws_url = ws_url
        self.session = requests.Session()
        self.websocket = None
        self.ws_connected = False
        self.callbacks = {}
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 5
        
        # Set default headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'NeoHunter-GUI/1.0'
        })
    
    def connect(self) -> bool:
        """Establish connection to the backend"""
        try:
            # Test HTTP connection
            response = self.session.get(f"{self.base_url}/api/health", timeout=5)
            if response.status_code == 200:
                st.session_state.api_connected = True
                self.reconnect_attempts = 0
                
                # Start WebSocket connection
                self._start_websocket()
                return True
            else:
                st.session_state.api_connected = False
                return False
        except Exception as e:
            st.session_state.api_connected = False
            print(f"API connection failed: {e}")
            return False
    
    def _start_websocket(self):
        """Start WebSocket connection for real-time updates"""
        def ws_thread():
            while not self.ws_connected and self.reconnect_attempts < self.max_reconnect_attempts:
                try:
                    self.websocket = websocket.WebSocketApp(
                        self.ws_url,
                        on_open=self._on_ws_open,
                        on_message=self._on_ws_message,
                        on_error=self._on_ws_error,
                        on_close=self._on_ws_close
                    )
                    self.websocket.run_forever()
                except Exception as e:
                    print(f"WebSocket connection error: {e}")
                    self.reconnect_attempts += 1
                    time.sleep(2 ** self.reconnect_attempts)  # Exponential backoff
        
        ws_thread = threading.Thread(target=ws_thread, daemon=True)
        ws_thread.start()
    
    def _on_ws_open(self, ws):
        """WebSocket connection opened"""
        self.ws_connected = True
        self.reconnect_attempts = 0
        print("WebSocket connected")
    
    def _on_ws_message(self, ws, message):
        """Handle incoming WebSocket messages"""
        try:
            data = json.loads(message)
            self._handle_websocket_message(data)
        except json.JSONDecodeError:
            print(f"Invalid JSON received: {message}")
        except Exception as e:
            print(f"Error handling WebSocket message: {e}")
    
    def _on_ws_error(self, ws, error):
        """Handle WebSocket errors"""
        print(f"WebSocket error: {error}")
        self.ws_connected = False
    
    def _on_ws_close(self, ws, close_status_code, close_msg):
        """WebSocket connection closed"""
        self.ws_connected = False
        print(f"WebSocket closed: {close_status_code} - {close_msg}")
    
    def _handle_websocket_message(self, data: Dict[str, Any]):
        """Process incoming WebSocket data"""
        message_type = data.get('type')
        
        if message_type == 'slo_update':
            # Handle SLO updates for canvas visualization
            if 'slo_update_callback' in self.callbacks:
                self.callbacks['slo_update_callback'](data)
        
        elif message_type == 'hunter_status':
            # Handle Hunter's Pulse updates
            if 'hunter_status_callback' in self.callbacks:
                self.callbacks['hunter_status_callback'](data)
        
        elif message_type == 'resource_update':
            # Handle resource monitoring updates
            if 'resource_update_callback' in self.callbacks:
                self.callbacks['resource_update_callback'](data)
        
        elif message_type == 'achievement':
            # Handle achievement notifications
            if 'achievement_callback' in self.callbacks:
                self.callbacks['achievement_callback'](data)
    
    def register_callback(self, event_type: str, callback: Callable):
        """Register callback for specific WebSocket events"""
        callback_key = f"{event_type}_callback"
        self.callbacks[callback_key] = callback
    
    def send_slo(self, slo: Dict[str, Any]) -> bool:
        """Send Standardized Logic Object to backend"""
        try:
            response = self.session.post(
                f"{self.base_url}/api/slo",
                json=slo,
                timeout=10
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Failed to send SLO: {e}")
            return False
    
    def get_session_status(self, session_id: str = None) -> Dict[str, Any]:
        """Get current session status"""
        if not session_id:
            session_id = st.session_state.get('session_id')
        
        try:
            response = self.session.get(
                f"{self.base_url}/api/sessions/{session_id}/status",
                timeout=5
            )
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception as e:
            print(f"Failed to get session status: {e}")
            return {}
    
    def start_reconnaissance(self, target: str, scope: List[str] = None) -> str:
        """Start a reconnaissance session"""
        try:
            payload = {
                'target': target,
                'scope': scope or [],
                'session_id': st.session_state.get('session_id'),
                'persona': st.session_state.get('persona'),
                'cognitive_mode': st.session_state.get('cognitive_mode')
            }
            
            response = self.session.post(
                f"{self.base_url}/api/workflow/recon",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('session_id', '')
            return ''
        except Exception as e:
            print(f"Failed to start reconnaissance: {e}")
            return ''
    
    def send_chat_message(self, message: str, session_id: str = None) -> str:
        """Send chat message to the AI co-pilot"""
        if not session_id:
            session_id = st.session_state.get('session_id')
        
        try:
            payload = {
                'message': message,
                'session_id': session_id,
                'persona': st.session_state.get('persona'),
                'cognitive_mode': st.session_state.get('cognitive_mode')
            }
            
            response = self.session.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '')
            return ''
        except Exception as e:
            print(f"Failed to send chat message: {e}")
            return ''
    
    def get_hunter_stats(self) -> Dict[str, Any]:
        """Get JobHunter subprocess statistics"""
        try:
            response = self.session.get(
                f"{self.base_url}/api/jobhunter/stats",
                timeout=5
            )
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception as e:
            print(f"Failed to get hunter stats: {e}")
            return {}
    
    def toggle_hunter(self, enabled: bool) -> bool:
        """Toggle JobHunter subprocess"""
        try:
            payload = {'enabled': enabled}
            response = self.session.post(
                f"{self.base_url}/api/jobhunter/toggle",
                json=payload,
                timeout=10
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Failed to toggle hunter: {e}")
            return False
    
    def get_mcp_tool_status(self) -> Dict[str, Any]:
        """Get status of all MCP tools"""
        try:
            response = self.session.get(
                f"{self.base_url}/api/mcp/status",
                timeout=5
            )
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception as e:
            print(f"Failed to get MCP status: {e}")
            return {}
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics"""
        try:
            response = self.session.get(
                f"{self.base_url}/api/system/stats",
                timeout=5
            )
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception as e:
            print(f"Failed to get system stats: {e}")
            return {}
    
    def create_terminal_session(self) -> str:
        """Create a new terminal session"""
        try:
            payload = {
                'session_id': st.session_state.get('session_id'),
                'persona': st.session_state.get('persona')
            }
            
            response = self.session.post(
                f"{self.base_url}/api/terminal/create",
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('session_id', '')
            return ''
        except Exception as e:
            print(f"Failed to create terminal session: {e}")
            return ''
    
    def send_terminal_command(self, session_id: str, command: str) -> bool:
        """Send command to terminal session"""
        try:
            payload = {
                'session_id': session_id,
                'command': command
            }
            
            response = self.session.post(
                f"{self.base_url}/api/terminal/execute",
                json=payload,
                timeout=30
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Failed to send terminal command: {e}")
            return False
    
    def close_terminal_session(self, session_id: str) -> bool:
        """Close terminal session"""
        try:
            response = self.session.delete(
                f"{self.base_url}/api/terminal/{session_id}",
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Failed to close terminal session: {e}")
            return False
    
    def get_bounty_inbox(self) -> List[Dict[str, Any]]:
        """Get bounty inbox from JobHunter"""
        try:
            response = self.session.get(
                f"{self.base_url}/api/bounty/inbox",
                timeout=10
            )
            if response.status_code == 200:
                return response.json().get('bounties', [])
            return []
        except Exception as e:
            print(f"Failed to get bounty inbox: {e}")
            return []
    
    def accept_bounty(self, bounty_id: str) -> bool:
        """Accept a bounty from the inbox"""
        try:
            payload = {'bounty_id': bounty_id}
            response = self.session.post(
                f"{self.base_url}/api/bounty/accept",
                json=payload,
                timeout=10
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Failed to accept bounty: {e}")
            return False
    
    def dismiss_bounty(self, bounty_id: str) -> bool:
        """Dismiss a bounty from the inbox"""
        try:
            payload = {'bounty_id': bounty_id}
            response = self.session.post(
                f"{self.base_url}/api/bounty/dismiss",
                json=payload,
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Failed to dismiss bounty: {e}")
            return False
    
    def activate_kill_switch(self) -> bool:
        """Activate the safety kill switch"""
        try:
            payload = {
                'session_id': st.session_state.get('session_id'),
                'reason': 'User activated kill switch'
            }
            
            response = self.session.post(
                f"{self.base_url}/api/safety/killswitch",
                json=payload,
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Failed to activate kill switch: {e}")
            return False

def initialize_api_client() -> NeoHunterAPI:
    """Initialize and return the API client"""
    api_client = NeoHunterAPI()
    
    # Register WebSocket callbacks
    def handle_slo_update(data):
        # Update SLO canvas data
        if 'slo_canvas_data' in st.session_state:
            slo = data.get('slo', {})
            node = slo.get('node', {})
            
            # Add node to canvas
            node_data = {
                'id': f"node_{slo.get('meta', {}).get('turn_id', 0)}",
                'type': node.get('type', 'UNKNOWN'),
                'label': node.get('label', ''),
                'description': node.get('description', ''),
                'x': 100 + (len(st.session_state.slo_canvas_data.get('nodes', [])) * 150),
                'y': 100,
                'timestamp': datetime.now().isoformat()
            }
            
            st.session_state.slo_canvas_data['nodes'].append(node_data)
            
            # Add edge from previous node
            nodes = st.session_state.slo_canvas_data.get('nodes', [])
            if len(nodes) > 1:
                edge_data = {
                    'from': nodes[-2]['id'],
                    'to': nodes[-1]['id'],
                    'type': 'slo_flow'
                }
                st.session_state.slo_canvas_data['edges'].append(edge_data)
    
    def handle_hunter_status(data):
        # Update Hunter's Pulse status
        st.session_state.hunter_status = data.get('status', 'idle')
        st.session_state.hunter_stats = data.get('stats', {})
    
    def handle_resource_update(data):
        # Update resource monitoring
        if 'resource_monitor' in st.session_state:
            st.session_state.resource_monitor.update(data.get('metrics', {}))
    
    def handle_achievement(data):
        # Show achievement notification
        achievement = data.get('achievement', {})
        st.session_state.achievements.append(achievement)
        
        # This will trigger a rerun to show the achievement
        if 'achievement_toast' not in st.session_state:
            st.session_state.achievement_toast = achievement
    
    api_client.register_callback('slo', handle_slo_update)
    api_client.register_callback('hunter', handle_hunter_status)
    api_client.register_callback('resource', handle_resource_update)
    api_client.register_callback('achievement', handle_achievement)
    
    # Attempt initial connection
    api_client.connect()
    
    return api_client

def get_api_client() -> Optional[NeoHunterAPI]:
    """Get the current API client from session state"""
    return st.session_state.get('api_client')

def make_api_request(method: str, endpoint: str, data: Dict[str, Any] = None) -> Dict[str, Any]:
    """Make a generic API request"""
    api_client = get_api_client()
    if not api_client:
        return {'error': 'API client not initialized'}
    
    try:
        url = f"{api_client.base_url}{endpoint}"
        
        if method.upper() == 'GET':
            response = api_client.session.get(url, timeout=10)
        elif method.upper() == 'POST':
            response = api_client.session.post(url, json=data, timeout=30)
        elif method.upper() == 'PUT':
            response = api_client.session.put(url, json=data, timeout=30)
        elif method.upper() == 'DELETE':
            response = api_client.session.delete(url, timeout=10)
        else:
            return {'error': f'Unsupported method: {method}'}
        
        if response.status_code == 200:
            return response.json()
        else:
            return {'error': f'HTTP {response.status_code}: {response.text}'}
    
    except Exception as e:
        return {'error': str(e)}
