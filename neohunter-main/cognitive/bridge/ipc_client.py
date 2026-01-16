"""
IPC Bridge for NeoHunter
Handles communication between Python cognitive layer and Go backend
"""

import asyncio
import json
import logging
import subprocess
import threading
import time
from typing import Dict, List, Optional, Any, Callable, Generator
from datetime import datetime
import queue

from ..schemas.slo import StandardizedLogicObject, SLOCollection
from .serializer import SLOEncoder, SLODecoder


class IPCClient:
    """Client for IPC communication with Go backend"""
    
    def __init__(self, mode: str = "stdio", command: str = None):
        self.mode = mode
        self.command = command or "go run cmd/neohunter/main.go"
        self.process = None
        self.input_queue = queue.Queue()
        self.output_queue = queue.Queue()
        self.is_running = False
        self.encoder = SLOEncoder()
        self.decoder = SLODecoder()
        self.callbacks = {}
        self.logger = logging.getLogger(__name__)
        
    def start(self) -> bool:
        """Start the IPC communication"""
        try:
            if self.mode == "stdio":
                return self._start_stdio()
            else:
                raise ValueError(f"Unsupported IPC mode: {self.mode}")
        except Exception as e:
            self.logger.error(f"Failed to start IPC client: {e}")
            return False
    
    def _start_stdio(self) -> bool:
        """Start stdio-based IPC communication"""
        try:
            self.process = subprocess.Popen(
                self.command.split(),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=0
            )
            
            self.is_running = True
            
            # Start background threads for communication
            threading.Thread(target=self._read_output, daemon=True).start()
            threading.Thread(target=self._write_input, daemon=True).start()
            
            self.logger.info("IPC client started successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start stdio IPC: {e}")
            return False
    
    def stop(self):
        """Stop the IPC communication"""
        self.is_running = False
        
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
            except Exception as e:
                self.logger.error(f"Error stopping process: {e}")
    
    def _read_output(self):
        """Background thread to read output from Go process"""
        while self.is_running and self.process:
            try:
                line = self.process.stdout.readline()
                if not line:
                    break
                
                line = line.strip()
                if not line:
                    continue
                
                # Try to parse as JSON
                try:
                    data = json.loads(line)
                    self._handle_message(data)
                except json.JSONDecodeError:
                    self.logger.warning(f"Invalid JSON from Go: {line}")
                    
            except Exception as e:
                self.logger.error(f"Error reading output: {e}")
                break
    
    def _write_input(self):
        """Background thread to write input to Go process"""
        while self.is_running:
            try:
                message = self.input_queue.get(timeout=1)
                if self.process and self.process.stdin:
                    json_data = json.dumps(message, separators=(',', ':'))
                    self.process.stdin.write(json_data + '\n')
                    self.process.stdin.flush()
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"Error writing input: {e}")
                break
    
    def _handle_message(self, data: Dict[str, Any]):
        """Handle incoming message from Go backend"""
        message_type = data.get('type')
        
        if message_type == 'slo_update':
            # Handle SLO update
            slo_data = data.get('slo')
            if slo_data:
                slo = self.decoder.slo_from_dict(slo_data)
                self._trigger_callback('slo_update', slo)
        
        elif message_type == 'status_update':
            # Handle status update
            status = data.get('status')
            self._trigger_callback('status_update', status)
        
        elif message_type == 'error':
            # Handle error
            error = data.get('error')
            self.logger.error(f"Go backend error: {error}")
            self._trigger_callback('error', error)
        
        elif message_type == 'heartbeat':
            # Handle heartbeat
            self._trigger_callback('heartbeat', data)
    
    def _trigger_callback(self, event_type: str, data: Any):
        """Trigger registered callbacks"""
        if event_type in self.callbacks:
            try:
                self.callbacks[event_type](data)
            except Exception as e:
                self.logger.error(f"Callback error for {event_type}: {e}")
    
    def register_callback(self, event_type: str, callback: Callable):
        """Register callback for specific events"""
        self.callbacks[event_type] = callback
    
    def send_slo(self, slo: StandardizedLogicObject) -> bool:
        """Send SLO to Go backend"""
        if not self.is_running:
            self.logger.error("IPC client not running")
            return False
        
        try:
            message = {
                'type': 'slo_submission',
                'slo': self.encoder.slo_to_dict(slo),
                'timestamp': datetime.now().isoformat()
            }
            
            self.input_queue.put(message)
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send SLO: {e}")
            return False
    
    def receive_slo(self) -> Optional[StandardizedLogicObject]:
        """Receive SLO from Go backend"""
        try:
            # This is a simplified implementation
            # In practice, you'd want proper async handling
            return None
        except Exception as e:
            self.logger.error(f"Failed to receive SLO: {e}")
            return None
    
    def send_message(self, message_type: str, data: Dict[str, Any]) -> bool:
        """Send generic message to Go backend"""
        if not self.is_running:
            self.logger.error("IPC client not running")
            return False
        
        try:
            message = {
                'type': message_type,
                'data': data,
                'timestamp': datetime.now().isoformat()
            }
            
            self.input_queue.put(message)
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send message: {e}")
            return False
    
    def request_workflow_start(self, target: str, scope: List[str], persona: str) -> bool:
        """Request workflow start from Go backend"""
        data = {
            'target': target,
            'scope': scope,
            'persona': persona
        }
        
        return self.send_message('workflow_start', data)
    
    def request_slo_collection(self, session_id: str) -> bool:
        """Request SLO collection from Go backend"""
        data = {
            'session_id': session_id
        }
        
        return self.send_message('slo_collection_request', data)
    
    def get_status(self) -> Dict[str, Any]:
        """Get current IPC client status"""
        return {
            'is_running': self.is_running,
            'mode': self.mode,
            'process_active': self.process is not None and self.process.poll() is None,
            'callbacks_registered': list(self.callbacks.keys())
        }


class IPCServer:
    """Server for IPC communication (Go side simulation)"""
    
    def __init__(self):
        self.clients = {}
        self.is_running = False
        self.logger = logging.getLogger(__name__)
    
    def start(self):
        """Start the IPC server"""
        self.is_running = True
        self.logger.info("IPC server started")
    
    def stop(self):
        """Stop the IPC server"""
        self.is_running = False
        self.logger.info("IPC server stopped")
    
    def register_client(self, client_id: str, client: IPCClient):
        """Register a client connection"""
        self.clients[client_id] = client
        self.logger.info(f"Client {client_id} registered")
    
    def broadcast_message(self, message_type: str, data: Dict[str, Any]):
        """Broadcast message to all clients"""
        for client_id, client in self.clients.items():
            try:
                client.send_message(message_type, data)
            except Exception as e:
                self.logger.error(f"Failed to send to client {client_id}: {e}")
    
    def send_slo_to_client(self, client_id: str, slo: StandardizedLogicObject):
        """Send SLO to specific client"""
        if client_id in self.clients:
            self.clients[client_id].send_slo(slo)
    
    def get_client_count(self) -> int:
        """Get number of connected clients"""
        return len(self.clients)


class StreamFrame:
    """Represents a streaming frame of data"""
    
    def __init__(self, frame_type: str, data: Any, frame_id: str = None):
        self.frame_type = frame_type
        self.data = data
        self.frame_id = frame_id or str(int(time.time() * 1000))
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'frame_type': self.frame_type,
            'data': self.data,
            'frame_id': self.frame_id,
            'timestamp': self.timestamp.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'StreamFrame':
        """Create from dictionary"""
        frame = cls(
            frame_type=data['frame_type'],
            data=data['data'],
            frame_id=data.get('frame_id')
        )
        # Note: Timestamp parsing would need to be implemented
        return frame


class IPCStream:
    """Manages streaming communication"""
    
    def __init__(self, client: IPCClient):
        self.client = client
        self.stream_id = f"stream_{int(time.time())}"
        self.is_active = False
        self.callbacks = {}
        self.logger = logging.getLogger(__name__)
    
    def start_stream(self) -> bool:
        """Start streaming"""
        if not self.client.is_running:
            return False
        
        # Register for streaming callbacks
        self.client.register_callback('stream_frame', self._handle_stream_frame)
        
        # Request stream start
        success = self.client.send_message('stream_start', {
            'stream_id': self.stream_id
        })
        
        if success:
            self.is_active = True
        
        return success
    
    def stop_stream(self):
        """Stop streaming"""
        if self.is_active:
            self.client.send_message('stream_stop', {
                'stream_id': self.stream_id
            })
            self.is_active = False
    
    def _handle_stream_frame(self, frame_data: Dict[str, Any]):
        """Handle incoming stream frame"""
        try:
            frame = StreamFrame.from_dict(frame_data)
            
            # Trigger frame callbacks
            if frame.frame_type in self.callbacks:
                for callback in self.callbacks[frame.frame_type]:
                    try:
                        callback(frame)
                    except Exception as e:
                        self.logger.error(f"Frame callback error: {e}")
            
        except Exception as e:
            self.logger.error(f"Error handling stream frame: {e}")
    
    def register_frame_callback(self, frame_type: str, callback: Callable):
        """Register callback for specific frame types"""
        if frame_type not in self.callbacks:
            self.callbacks[frame_type] = []
        self.callbacks[frame_type].append(callback)
    
    def stream_results(self) -> Generator[StreamFrame, None, None]:
        """Generator that yields streaming results"""
        # This would be implemented with proper async handling
        # For now, it's a placeholder
        pass


# Global IPC instances
_global_ipc_client = None
_global_ipc_server = None
_ipc_lock = threading.Lock()


def get_ipc_client() -> Optional[IPCClient]:
    """Get the global IPC client instance"""
    global _global_ipc_client
    with _ipc_lock:
        return _global_ipc_client


def set_ipc_client(client: IPCClient):
    """Set the global IPC client instance"""
    global _global_ipc_client
    with _ipc_lock:
        _global_ipc_client = client


def initialize_ipc(mode: str = "stdio", command: str = None) -> IPCClient:
    """Initialize and return IPC client"""
    client = IPCClient(mode=mode, command=command)
    
    if client.start():
        set_ipc_client(client)
        return client
    else:
        return None


def send_slo_to_go(slo: StandardizedLogicObject) -> bool:
    """Convenience function to send SLO to Go backend"""
    client = get_ipc_client()
    if client:
        return client.send_slo(slo)
    return False


def receive_slo_from_go() -> Optional[StandardizedLogicObject]:
    """Convenience function to receive SLO from Go backend"""
    client = get_ipc_client()
    if client:
        return client.receive_slo()
    return None


def start_workflow(target: str, scope: List[str], persona: str) -> bool:
    """Convenience function to start a workflow"""
    client = get_ipc_client()
    if client:
        return client.request_workflow_start(target, scope, persona)
    return False


# Message type constants
MESSAGE_TYPE_SLO_SUBMISSION = "slo_submission"
MESSAGE_TYPE_WORKFLOW_START = "workflow_start"
MESSAGE_TYPE_SLO_COLLECTION_REQUEST = "slo_collection_request"
MESSAGE_TYPE_HEARTBEAT = "heartbeat"
MESSAGE_TYPE_ERROR = "error"
MESSAGE_TYPE_STATUS_UPDATE = "status_update"
MESSAGE_TYPE_STREAM_START = "stream_start"
MESSAGE_TYPE_STREAM_STOP = "stream_stop"
MESSAGE_TYPE_STREAM_FRAME = "stream_frame"

# Frame type constants
FRAME_TYPE_SLO_UPDATE = "slo_update"
FRAME_TYPE_STATUS_UPDATE = "status_update"
FRAME_TYPE_ERROR = "error"
FRAME_TYPE_HEARTBEAT = "heartbeat"
FRAME_TYPE_PROGRESS = "progress"
FRAME_TYPE_COMPLETE = "complete"

