"""
NeoHunter SLO Canvas Component
Elite 95-Mode Cognitive Framework Visualization
Real-time decision tree visualization with turn-based elite reasoning
"""

import streamlit as st
import json
from datetime import datetime
from typing import Dict, List, Any
from core.state import create_slo
from core.theme import create_status_indicator, animate_element

# Import elite cognitive framework
try:
    from cognitive.schemas.enhanced_slo import CognitiveMode, EnhancedNodeType
except ImportError:
    # Fallback for demo mode
    CognitiveMode = None
    EnhancedNodeType = None

def render_slo_canvas():
    """Render the SLO Logic Tree Canvas with real-time visualization"""
    
    # Canvas header with controls
    render_canvas_header()
    
    # Canvas visualization
    render_canvas_visualization()
    
    # SLO details panel
    render_slo_details()
    
    # Canvas controls
    render_canvas_controls()

def render_canvas_header():
    """Render elite canvas header with 95-mode cognitive framework statistics"""
    
    # Get elite cognitive framework statistics
    elite_stats = get_elite_cognitive_stats()
    
    col1, col2, col3, col4 = st.columns([2, 1, 1, 1], gap="medium")
    
    with col1:
        st.markdown("### 🎨 Elite Logic Canvas")
        st.markdown("*95-Mode Cognitive Framework Visualization*")
        
        # Show framework status
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 1rem; margin-top: 0.5rem;">
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                <div style="width: 12px; height: 12px; background: #4ade80; border-radius: 50%;"></div>
                <span style="font-size: 0.875rem; color: var(--text-secondary);">Elite Framework Active</span>
            </div>
            <div style="font-size: 0.875rem; color: var(--steel-primary); font-weight: bold;">
                {elite_stats['total_modes']} Modes | {elite_stats['active_categories']} Categories
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # SLO statistics with elite enhancement
        slo_data = st.session_state.get('slo_canvas_data', {})
        nodes_count = len(slo_data.get('nodes', []))
        cognitive_coverage = elite_stats['cognitive_coverage']
        
        st.markdown(f"""
        <div class="void-card" style="text-align: center; padding: 0.75rem;">
            <div style="font-size: 1.5rem; margin-bottom: 0.25rem;">🔗</div>
            <div style="font-size: 0.875rem; color: var(--text-secondary);">Elite Nodes</div>
            <div style="font-size: 1.25rem; font-weight: bold; color: var(--steel-light);">{nodes_count}</div>
            <div style="font-size: 0.75rem; color: var(--text-secondary); margin-top: 0.25rem;">
                {cognitive_coverage:.1f}% Coverage
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        # Current elite cognitive mode with enhanced display
        current_mode = st.session_state.get('current_cognitive_mode', 'SURFACE_ENUMERATION')
        mode_info = get_cognitive_mode_info(current_mode)
        
        status_html = create_status_indicator(mode_info['color'], "small")
        
        st.markdown(f"""
        <div class="void-card" style="text-align: center; padding: 0.75rem;">
            <div style="font-size: 1.5rem; margin-bottom: 0.25rem;">{mode_info['icon']}</div>
            {status_html}
            <div style="font-size: 0.75rem; color: var(--text-secondary); margin-top: 0.25rem;">Elite Mode</div>
            <div style="font-size: 0.7rem; color: var(--steel-primary); font-weight: bold; margin-top: 0.25rem;">
                {current_mode.replace('_', ' ').title()}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        # Canvas controls with elite features
        if st.button("🔄", key="refresh_canvas", help="Refresh Elite Canvas", use_container_width=True):
            st.rerun()
        
        # Elite framework controls
        if st.button("📊", key="elite_stats", help="Elite Framework Statistics", use_container_width=True):
            show_elite_framework_stats()

def get_elite_cognitive_stats() -> Dict[str, Any]:
    """Get statistics for the elite 95-mode cognitive framework"""
    
    # Elite cognitive mode categories and their counts
    elite_categories = {
        'PERCEPTION': 6,      # SURFACE_ENUMERATION, BOUNDARY_IDENTIFICATION, etc.
        'MODELING': 5,        # SYSTEM_MODELING, STATE_MODELING, etc.
        'HYPOTHESIS': 5,      # HYPOTHESIS_GENERATION, WEAK_SIGNAL_DETECTION, etc.
        'ADVERSARIAL': 11,    # All adversarial reasoning modes
        'TEMPORAL': 14,       # All temporal reasoning modes
        'STATE_MACHINE': 8,   # State machine analysis modes
        'MUTATION': 3,        # Mutation testing modes
        'CORRELATION': 3,     # Cross-correlation modes
        'INTERPRETATION': 5,  # Interpretation and analysis modes
        'ABSTRACTION': 3,     # Abstraction and generalization modes
        'COMPOSITION': 3,     # Composition and chaining modes
        'EVALUATION': 4,      # Evaluation and assessment modes
        'META_COGNITIVE': 11, # Meta-cognitive reasoning modes
        'COMMUNICATION': 3,   # Communication and explanation modes
        'LEGACY': 8,          # Legacy compatibility modes
        'PROTOCOL': 3         # Protocol-specific modes
    }
    
    total_modes = sum(elite_categories.values())
    active_categories = len([cat for cat in elite_categories.values() if cat > 0])
    
    # Calculate cognitive coverage (based on active nodes in canvas)
    slo_data = st.session_state.get('slo_canvas_data', {})
    nodes_count = len(slo_data.get('nodes', []))
    cognitive_coverage = min(100.0, (nodes_count / total_modes) * 100) if nodes_count > 0 else 0.0
    
    return {
        'total_modes': total_modes,
        'active_categories': active_categories,
        'categories': elite_categories,
        'cognitive_coverage': cognitive_coverage,
        'elite_status': 'ACTIVE',
        'framework_version': 'Elite v1.0 (95 Modes)'
    }

def get_cognitive_mode_info(mode_name: str) -> Dict[str, Any]:
    """Get information about a specific cognitive mode"""
    
    mode_info_map = {
        'SURFACE_ENUMERATION': {'icon': '🔍', 'color': 'safe', 'category': 'PERCEPTION'},
        'CAPABILITY_RECOGNITION': {'icon': '🎯', 'color': 'active', 'category': 'PERCEPTION'},
        'BOUNDARY_IDENTIFICATION': {'icon': '🛡️', 'color': 'warning', 'category': 'PERCEPTION'},
        'CONTEXT_RECONSTRUCTION': {'icon': '🏗️', 'color': 'safe', 'category': 'PERCEPTION'},
        'SYSTEM_MODELING': {'icon': '⚙️', 'color': 'active', 'category': 'MODELING'},
        'STATE_MODELING': {'icon': '📊', 'color': 'active', 'category': 'MODELING'},
        'THREAT_MODELING': {'icon': '⚠️', 'color': 'danger', 'category': 'MODELING'},
        'HYPOTHESIS_GENERATION': {'icon': '💡', 'color': 'active', 'category': 'HYPOTHESIS'},
        'WEAK_SIGNAL_DETECTION': {'icon': '📡', 'color': 'warning', 'category': 'HYPOTHESIS'},
        'TEMPORAL_REASONING': {'icon': '⏰', 'color': 'active', 'category': 'TEMPORAL'},
        'RACE_CONDITION_DETECTION': {'icon': '🏃', 'color': 'danger', 'category': 'TEMPORAL'},
        'ADVERSARIAL_REASONING': {'icon': '⚔️', 'color': 'danger', 'category': 'ADVERSARIAL'},
        'CONSTRAINT_SUBVERSION': {'icon': '🔓', 'color': 'danger', 'category': 'ADVERSARIAL'},
        'EXPLANATION_SYNTHESIS': {'icon': '📝', 'color': 'safe', 'category': 'COMMUNICATION'},
        'ELITE_HUNTER_STRATEGY': {'icon': '🎯', 'color': 'active', 'category': 'META_COGNITIVE'},
        'COGNITIVE_FLOW_OPTIMIZATION': {'icon': '🌊', 'color': 'active', 'category': 'META_COGNITIVE'}
    }
    
    return mode_info_map.get(mode_name, {'icon': '🧠', 'color': 'idle', 'category': 'UNKNOWN'})

def show_elite_framework_stats():
    """Display detailed elite cognitive framework statistics"""
    
    stats = get_elite_cognitive_stats()
    
    with st.expander("📊 Elite Cognitive Framework Statistics", expanded=True):
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Cognitive Modes", f"{stats['total_modes']}")
            st.metric("Active Categories", f"{stats['active_categories']}")
            st.metric("Framework Status", "🟢 Elite Active")
        
        with col2:
            st.metric("Cognitive Coverage", f"{stats['cognitive_coverage']:.1f}%")
            st.metric("Elite Nodes", f"{len(st.session_state.get('slo_canvas_data', {}).get('nodes', []))}")
            st.metric("Version", "Elite v1.0")
        
        with col3:
            st.markdown("#### Top Categories")
            sorted_categories = sorted(stats['categories'].items(), key=lambda x: x[1], reverse=True)
            for category, count in sorted_categories[:5]:
                st.markdown(f"- **{category}**: {count} modes")
        
        # Detailed category breakdown
        st.markdown("#### Complete Category Breakdown")
        for category, count in stats['categories'].items():
            if count > 0:
                progress_color = "🟢" if count > 5 else "🟡" if count > 2 else "🔴"
                st.markdown(f"{progress_color} **{category}**: {count} cognitive modes")

def render_canvas_visualization():
    """Render the main SLO canvas visualization"""
    
    slo_data = st.session_state.get('slo_canvas_data', {})
    nodes = slo_data.get('nodes', [])
    edges = slo_data.get('edges', [])
    
    if not nodes:
        # Empty state
        st.markdown("""
        <div class="void-card" style="
            text-align: center; 
            padding: 4rem 2rem; 
            margin: 2rem 0;
            background: var(--void-medium);
            border: 2px dashed var(--border-color);
            border-radius: 12px;
            min-height: 400px;
        ">
            <div style="font-size: 4rem; margin-bottom: 1rem; opacity: 0.5;">🎨</div>
            <h3 style="color: var(--text-primary); margin-bottom: 1rem;">Empty Logic Tree</h3>
            <p style="color: var(--text-secondary); max-width: 400px; margin: 0 auto; line-height: 1.6;">
                The SLO decision tree will appear here as the AI agent thinks and takes actions.
                Start a reconnaissance or analysis session to see the logic flow.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Create initial SLO for demo
        if st.button("🌱 Seed Sample Logic Tree", use_container_width=True):
            create_sample_slo_tree()
            st.rerun()
        
        return
    
    # Render the visual canvas
    render_slo_tree_visualization(nodes, edges)

def render_slo_tree_visualization(nodes: List[Dict], edges: List[Dict]):
    """Render the SLO tree as an interactive visualization"""
    
    # Create canvas container
    st.markdown("""
    <div class="void-card" style="
        background: var(--void-black);
        border: 2px solid var(--steel-primary);
        border-radius: 12px;
        padding: 2rem;
        margin: 1rem 0;
        min-height: 500px;
        position: relative;
        overflow: hidden;
    ">
    """, unsafe_allow_html=True)
    
    # Node type configurations
    node_configs = {
        'OBSERVATION': {'icon': '👁️', 'color': 'safe', 'shape': 'circle'},
        'HYPOTHESIS': {'icon': '💡', 'color': 'active', 'shape': 'diamond'},
        'DECISION': {'icon': '⚡', 'color': 'warning', 'shape': 'hexagon'},
        'ACTION': {'icon': '⚙️', 'color': 'danger', 'shape': 'square'},
        'RESULT': {'icon': '📊', 'color': 'active', 'shape': 'circle'},
        'CONCLUSION': {'icon': '🎯', 'color': 'safe', 'shape': 'diamond'}
    }
    
    # Render nodes
    for i, node in enumerate(nodes):
        node_type = node.get('type', 'UNKNOWN')
        config = node_configs.get(node_type, {'icon': '❓', 'color': 'idle', 'shape': 'circle'})
        
        # Calculate position (simple grid layout)
        x_pos = 100 + (i % 4) * 200
        y_pos = 100 + (i // 4) * 150
        
        # Node styling
        node_class = "chess-pulse" if i == len(nodes) - 1 else ""
        status_html = create_status_indicator(config['color'], "small")
        
        # Render node
        node_html = f"""
        <div class="{node_class}" style="
            position: absolute;
            left: {x_pos}px;
            top: {y_pos}px;
            width: 160px;
            height: 100px;
            background: var(--void-medium);
            border: 2px solid var(--steel-light);
            border-radius: 8px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            z-index: 10;
        " onmouseover="
            this.style.transform='scale(1.05)';
            this.style.boxShadow='0 12px 35px rgba(75, 0, 130, 0.4)';
            this.style.borderColor='var(--steel-primary)';
        " onmouseout="
            this.style.transform='scale(1)';
            this.style.boxShadow='none';
            this.style.borderColor='var(--steel-light)';
        " onclick="showNodeDetails('{node.get('id', f'node_{i}')}')">
            <div style="font-size: 1.5rem; margin-bottom: 0.25rem;">{config['icon']}</div>
            <div style="font-size: 0.75rem; color: var(--text-primary); text-align: center; margin-bottom: 0.25rem;">
                {node.get('label', 'Unknown Node')}
            </div>
            {status_html}
        </div>
        """
        
        st.markdown(node_html, unsafe_allow_html=True)
    
    # Render edges (connections)
    for edge in edges:
        # Simple line rendering (in a real implementation, you'd use a proper graph library)
        # This is a simplified version for demonstration
        pass
    
    # Canvas controls overlay
    st.markdown(f"""
    <div style="
        position: absolute;
        top: 1rem;
        right: 1rem;
        background: var(--void-dark);
        border: 1px solid var(--border-color);
        border-radius: 6px;
        padding: 0.5rem;
        display: flex;
        gap: 0.5rem;
    ">
        <button onclick="zoomIn()" style="background: none; border: none; color: var(--text-primary); cursor: pointer;">🔍+</button>
        <button onclick="zoomOut()" style="background: none; border: none; color: var(--text-primary); cursor: pointer;">🔍-</button>
        <button onclick="resetView()" style="background: none; border: none; color: var(--text-primary); cursor: pointer;">🏠</button>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Node interaction controls
    render_node_controls()

def render_slo_details():
    """Render SLO details panel"""
    
    with st.expander("📋 SLO Details & History", expanded=True):
        
        slo_history = st.session_state.get('slo_history', [])
        
        if not slo_history:
            st.info("No SLO entries yet. Actions taken by the agent will be logged here.")
            return
        
        # SLO history table
        for i, slo in enumerate(slo_history[-10:]):  # Show last 10 entries
            with st.expander(f"SLO #{slo.get('meta', {}).get('turn_id', i)}: {slo.get('node', {}).get('label', 'Unknown')}"):
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("#### Node Information")
                    st.markdown(f"""
                    **Type:** {slo.get('node', {}).get('type', 'Unknown')}
                    **Label:** {slo.get('node', {}).get('label', 'Unknown')}
                    **Description:** {slo.get('node', {}).get('description', 'No description')}
                    **Cognitive Mode:** {slo.get('meta', {}).get('cognitive_mode', 'Unknown')}
                    **Persona:** {slo.get('meta', {}).get('persona', 'Unknown')}
                    """)
                
                with col2:
                    st.markdown("#### Control Parameters")
                    state_control = slo.get('state_control', {})
                    kinetic_intent = slo.get('kinetic_intent', {})
                    
                    st.markdown(f"""
                    **Safety Risk:** {kinetic_intent.get('safety_risk', 'Unknown')}
                    **Tool:** {kinetic_intent.get('tool', 'None')}
                    **Requires Approval:** {state_control.get('requires_user_approval', False)}
                    **Stop & Escalate:** {state_control.get('stop_and_escalate', False)}
                    **Timestamp:** {slo.get('meta', {}).get('timestamp', 'Unknown')}
                    """)
                
                # Logic trace
                logic_trace = slo.get('logic_trace', {})
                if logic_trace.get('premise') or logic_trace.get('reasoning'):
                    st.markdown("#### Logic Trace")
                    if logic_trace.get('premise'):
                        st.markdown("**Premise:**")
                        for premise in logic_trace['premise']:
                            st.markdown(f"- {premise}")
                    
                    if logic_trace.get('reasoning'):
                        st.markdown(f"**Reasoning:** {logic_trace['reasoning']}")
                    
                    confidence = logic_trace.get('confidence_score', 0)
                    st.markdown(f"**Confidence:** {confidence:.2f}")

def render_canvas_controls():
    """Render canvas control panel"""
    
    st.markdown("### 🎛️ Canvas Controls")
    
    col1, col2, col3, col4 = st.columns(4, gap="medium")
    
    with col1:
        if st.button("🆕 Add Node", use_container_width=True):
            add_manual_slo_node()
    
    with col2:
        if st.button("🧹 Clear Canvas", use_container_width=True):
            clear_slo_canvas()
    
    with col3:
        if st.button("💾 Export Tree", use_container_width=True):
            export_slo_tree()
    
    with col4:
        if st.button("📊 Analyze Path", use_container_width=True):
            analyze_slo_path()

def render_node_controls():
    """Render node interaction controls"""
    
    st.markdown("#### 🔗 Node Interactions")
    
    col1, col2, col3 = st.columns(3, gap="medium")
    
    with col1:
        if st.button("🔍 Focus Current", use_container_width=True):
            focus_current_node()
    
    with col2:
        if st.button("⏯️ Play/Pause", use_container_width=True):
            toggle_slo_animation()
    
    with col3:
        if st.button("⚙️ Auto Arrange", use_container_width=True):
            auto_arrange_nodes()

def create_sample_slo_tree():
    """Create a sample SLO tree for demonstration"""
    
    sample_nodes = [
        {
            'id': 'node_1',
            'type': 'OBSERVATION',
            'label': 'Initial Reconnaissance',
            'description': 'Discovered open ports and services',
            'x': 100, 'y': 100,
            'timestamp': datetime.now().isoformat()
        },
        {
            'id': 'node_2', 
            'type': 'HYPOTHESIS',
            'label': 'Web Service Analysis',
            'description': 'Web service may have authentication bypass',
            'x': 300, 'y': 100,
            'timestamp': datetime.now().isoformat()
        },
        {
            'id': 'node_3',
            'type': 'DECISION',
            'label': 'Select Attack Vector',
            'description': 'Choose between SQL injection or XSS',
            'x': 500, 'y': 100,
            'timestamp': datetime.now().isoformat()
        },
        {
            'id': 'node_4',
            'type': 'ACTION',
            'label': 'Execute SQL Injection',
            'description': 'Test for SQL injection vulnerabilities',
            'x': 300, 'y': 250,
            'timestamp': datetime.now().isoformat()
        },
        {
            'id': 'node_5',
            'type': 'RESULT',
            'label': 'SQL Injection Found',
            'description': 'Successfully exploited SQL injection',
            'x': 100, 'y': 250,
            'timestamp': datetime.now().isoformat()
        }
    ]
    
    sample_edges = [
        {'from': 'node_1', 'to': 'node_2', 'type': 'slo_flow'},
        {'from': 'node_2', 'to': 'node_3', 'type': 'slo_flow'},
        {'from': 'node_3', 'to': 'node_4', 'type': 'slo_flow'},
        {'from': 'node_4', 'to': 'node_5', 'type': 'slo_flow'}
    ]
    
    st.session_state.slo_canvas_data = {
        'nodes': sample_nodes,
        'edges': sample_edges,
        'current_path': ['node_1', 'node_2', 'node_3', 'node_4', 'node_5']
    }
    
    # Create corresponding SLO entries
    for i, node in enumerate(sample_nodes):
        create_slo(
            meta_type="DEMO",
            node_type=node['type'],
            label=node['label'],
            description=node['description']
        )

def add_manual_slo_node():
    """Add a manual SLO node to the canvas"""
    
    with st.form("add_slo_node"):
        st.markdown("### ➕ Add SLO Node")
        
        node_type = st.selectbox("Node Type", ["OBSERVATION", "HYPOTHESIS", "DECISION", "ACTION", "RESULT", "CONCLUSION"])
        label = st.text_input("Node Label", placeholder="Enter node label")
        description = st.text_area("Description", placeholder="Describe what this node represents")
        
        if st.form_submit_button("Add Node", use_container_width=True):
            if label and description:
                # Create new node
                slo_data = st.session_state.get('slo_canvas_data', {})
                nodes = slo_data.get('nodes', [])
                
                new_node = {
                    'id': f"node_{len(nodes)}",
                    'type': node_type,
                    'label': label,
                    'description': description,
                    'x': 100 + (len(nodes) % 4) * 200,
                    'y': 100 + (len(nodes) // 4) * 150,
                    'timestamp': datetime.now().isoformat()
                }
                
                nodes.append(new_node)
                slo_data['nodes'] = nodes
                st.session_state.slo_canvas_data = slo_data
                
                # Create SLO entry
                create_slo(
                    meta_type="MANUAL",
                    node_type=node_type,
                    label=label,
                    description=description
                )
                
                st.success(f"Node '{label}' added to canvas")
                st.rerun()
            else:
                st.error("Please provide both label and description")

def clear_slo_canvas():
    """Clear the SLO canvas"""
    
    if st.warning("Clear all nodes from the canvas?"):
        st.session_state.slo_canvas_data = {'nodes': [], 'edges': [], 'current_path': []}
        st.session_state.slo_history = []
        st.success("Canvas cleared")
        st.rerun()

def export_slo_tree():
    """Export SLO tree as JSON"""
    
    slo_data = st.session_state.get('slo_canvas_data', {})
    if slo_data.get('nodes'):
        export_data = {
            'exported_at': datetime.now().isoformat(),
            'canvas_data': slo_data,
            'slo_history': st.session_state.get('slo_history', [])
        }
        
        st.download_button(
            label="💾 Download SLO Tree JSON",
            data=json.dumps(export_data, indent=2),
            file_name=f"slo_tree_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    else:
        st.info("No data to export")

def analyze_slo_path():
    """Analyze the current SLO decision path"""
    
    slo_history = st.session_state.get('slo_history', [])
    if not slo_history:
        st.info("No SLO path to analyze")
        return
    
    st.markdown("### 📊 SLO Path Analysis")
    
    # Analyze path characteristics
    node_types = [slo.get('node', {}).get('type', 'Unknown') for slo in slo_history]
    cognitive_modes = [slo.get('meta', {}).get('cognitive_mode', 'Unknown') for slo in slo_history]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Node Type Distribution")
        for node_type in set(node_types):
            count = node_types.count(node_type)
            st.markdown(f"- **{node_type}**: {count} nodes")
    
    with col2:
        st.markdown("#### Cognitive Mode Usage")
        for mode in set(cognitive_modes):
            count = cognitive_modes.count(mode)
            st.markdown(f"- **{mode}**: {count} nodes")

def focus_current_node():
    """Focus on the current/active node in the canvas"""
    st.info("Focus feature would center the view on the current node")

def toggle_slo_animation():
    """Toggle animation of SLO flow"""
    st.info("Animation control for SLO flow visualization")

def auto_arrange_nodes():
    """Automatically arrange nodes in the canvas"""
    st.info("Auto-arrange would optimize node positioning")

def get_canvas_statistics() -> Dict[str, Any]:
    """Get canvas usage statistics"""
    
    slo_data = st.session_state.get('slo_canvas_data', {})
    nodes = slo_data.get('nodes', [])
    edges = slo_data.get('edges', [])
    
    return {
        'total_nodes': len(nodes),
        'total_edges': len(edges),
        'node_types': {},
        'avg_confidence': 0,
        'total_decisions': 0
    }
