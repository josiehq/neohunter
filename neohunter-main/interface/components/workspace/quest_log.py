"""
NeoHunter Quest Log Component
Bounty management and progress tracking with RPG-style quest cards
"""

import streamlit as st
from datetime import datetime, timedelta
from typing import Dict, List, Any
from core.state import create_slo, update_turn_id
from core.theme import create_metric_card, create_status_indicator
from core.api import get_api_client

def render_quest_log():
    """Render the quest log with RPG-style bounty management"""
    
    # Quest log header with stats
    render_quest_stats()
    
    # Active quests section
    render_active_quests()
    
    # Completed quests section
    render_completed_quests()
    
    # Quest templates section
    render_quest_templates()

def render_quest_stats():
    """Render quest statistics in the header"""
    
    # Get quest data
    active_quests = st.session_state.get('active_scans', [])
    completed_quests = st.session_state.get('findings', [])
    bounty_inbox = st.session_state.get('bounty_inbox', [])
    
    # Calculate stats
    total_bounties = len(bounty_inbox) + len(active_quests) + len(completed_quests)
    active_count = len(active_quests)
    completed_count = len(completed_quests)
    total_rewards = sum(q.get('reward', 0) for q in completed_quests)
    
    # Render stats as metric cards
    col1, col2, col3, col4 = st.columns(4, gap="medium")
    
    with col1:
        st.markdown(create_metric_card("Active Quests", str(active_count), "Currently hunting"), unsafe_allow_html=True)
    
    with col2:
        st.markdown(create_metric_card("Completed", str(completed_count), "Bounties secured"), unsafe_allow_html=True)
    
    with col3:
        st.markdown(create_metric_card("Total Bounties", str(total_bounties), "All time"), unsafe_allow_html=True)
    
    with col4:
        st.markdown(create_metric_card("Total Rewards", f"${total_rewards:,}", "USD earned"), unsafe_allow_html=True)

def render_active_quests():
    """Render active quests with progress tracking"""
    
    st.markdown("### 🔄 Active Quests")
    
    active_quests = st.session_state.get('active_scans', [])
    
    if not active_quests:
        st.markdown("""
        <div class="void-card" style="text-align: center; padding: 2rem; margin: 1rem 0;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🎯</div>
            <h3 style="color: var(--text-primary); margin-bottom: 0.5rem;">No Active Quests</h3>
            <p style="color: var(--text-secondary); margin-bottom: 1rem;">Start hunting to see your active missions here</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Quick start quest button
        if st.button("🚀 Start New Quest", use_container_width=True):
            start_new_quest()
        
        return
    
    # Render each active quest
    for i, quest in enumerate(active_quests):
        render_quest_card(quest, i, is_active=True)

def render_completed_quests():
    """Render completed quests with results"""
    
    st.markdown("### ✅ Completed Quests")
    
    completed_quests = st.session_state.get('findings', [])
    
    if not completed_quests:
        st.markdown("""
        <div class="void-card" style="text-align: center; padding: 2rem; margin: 1rem 0;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🏆</div>
            <h3 style="color: var(--text-primary); margin-bottom: 0.5rem;">No Completed Quests</h3>
            <p style="color: var(--text-secondary);">Completed bounties will appear here</p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Filter options for completed quests
    filter_options = ["All", "This Week", "This Month", "High Severity", "Critical"]
    selected_filter = st.selectbox("Filter Completed Quests", filter_options, key="completed_filter")
    
    # Apply filters
    filtered_quests = filter_completed_quests(completed_quests, selected_filter)
    
    # Render filtered quests
    for i, quest in enumerate(filtered_quests):
        render_quest_card(quest, i, is_active=False)

def render_quest_templates():
    """Render saved quest templates"""
    
    with st.expander("📋 Quest Templates", expanded=False):
        
        session_templates = st.session_state.get('session_templates', [])
        
        if not session_templates:
            st.info("No quest templates saved yet. Save your current session as a template for future use.")
            return
        
        # Render template grid
        cols = st.columns(2, gap="medium")
        
        for i, template in enumerate(session_templates):
            with cols[i % 2]:
                render_template_card(template, i)

def render_quest_card(quest: Dict[str, Any], index: int, is_active: bool = True):
    """Render individual quest card with RPG styling"""
    
    title = quest.get('title', quest.get('target', 'Unknown Target'))
    platform = quest.get('platform', 'Unknown').title()
    status = quest.get('status', 'active' if is_active else 'completed')
    progress = quest.get('progress', 0)
    reward = quest.get('reward', 0)
    severity = quest.get('severity', 'Medium')
    start_time = quest.get('start_time', datetime.now().isoformat())
    findings_count = len(quest.get('findings', []))
    
    # Status styling
    status_config = {
        'active': {'icon': '🔄', 'color': 'warning'},
        'scanning': {'icon': '🔍', 'color': 'active'},
        'analyzing': {'icon': '🧠', 'color': 'active'},
        'exploiting': {'icon': '💥', 'color': 'danger'},
        'completed': {'icon': '✅', 'color': 'safe'},
        'failed': {'icon': '❌', 'color': 'danger'}
    }
    
    current_status = status_config.get(status, status_config['active'])
    
    # Severity colors
    severity_colors = {
        'Low': 'safe',
        'Medium': 'warning',
        'High': 'danger',
        'Critical': 'danger'
    }
    severity_color = severity_colors.get(severity, 'warning')
    
    # Time calculation
    start_datetime = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
    duration = datetime.now() - start_datetime.replace(tzinfo=None)
    duration_str = format_duration(duration)
    
    # Platform icons
    platform_icons = {
        'hackerone': '🟢',
        'bugcrowd': '🔴',
        'intigriti': '🔵'
    }
    platform_icon = platform_icons.get(platform.lower(), '⚪')
    
    # Quest card HTML
    quest_card_html = f"""
    <div class="void-card" style="
        margin: 1rem 0; 
        padding: 1.5rem; 
        background: var(--void-medium);
        border: 2px solid var(--border-color);
        border-radius: 12px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    " onmouseover="
        this.style.transform='translateY(-4px)';
        this.style.boxShadow='0 12px 35px rgba(75, 0, 130, 0.3)';
        this.style.borderColor='var(--steel-primary)';
    " onmouseout="
        this.style.transform='translateY(0)';
        this.style.boxShadow='none';
        this.style.borderColor='var(--border-color)';
    ">
        <!-- Quest Header -->
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1rem;">
            <div style="flex: 1;">
                <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
                    <span style="font-size: 1.5rem;">{current_status['icon']}</span>
                    <h3 style="margin: 0; color: var(--text-primary); font-size: 1.25rem;">{title}</h3>
                    {create_status_indicator(severity_color, "small")}
                </div>
                <div style="display: flex; align-items: center; gap: 1rem; font-size: 0.875rem; color: var(--text-secondary);">
                    <span>{platform_icon} {platform}</span>
                    <span>⏱️ {duration_str}</span>
                    <span>🔍 {findings_count} findings</span>
                </div>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 1.5rem; font-weight: bold; color: var(--accent-success); margin-bottom: 0.25rem;">
                    ${reward:,}
                </div>
                <div style="font-size: 0.75rem; color: var(--text-secondary);">Potential Reward</div>
            </div>
        </div>
        
        <!-- Progress Bar -->
        <div style="margin: 1rem 0;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                <span style="font-size: 0.875rem; color: var(--text-primary);">Progress</span>
                <span style="font-size: 0.875rem; color: var(--text-secondary);">{progress}%</span>
            </div>
            <div class="xp-bar" style="height: 12px;">
                <div class="xp-fill" style="width: {progress}%; transition: width 0.8s cubic-bezier(0.4, 0, 0.2, 1);"></div>
            </div>
        </div>
        
        <!-- Cognitive Mode Indicator -->
        <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem; padding: 0.5rem; background: var(--void-dark); border-radius: 6px;">
            <span style="font-size: 1rem;">🧠</span>
            <span style="font-size: 0.875rem; color: var(--text-primary);">Mode: {quest.get('cognitive_mode', 'RECON')}</span>
        </div>
    </div>
    """
    
    st.markdown(quest_card_html, unsafe_allow_html=True)
    
    # Quest actions
    render_quest_actions(quest, index, is_active)

def render_quest_actions(quest: Dict[str, Any], index: int, is_active: bool):
    """Render action buttons for quest cards"""
    
    col1, col2, col3, col4 = st.columns(4, gap="small")
    
    with col1:
        if st.button("👁️ View", key=f"view_quest_{index}", use_container_width=True):
            view_quest_details(quest)
    
    with col2:
        if is_active:
            if st.button("⏸️ Pause", key=f"pause_quest_{index}", use_container_width=True):
                pause_quest(quest)
        else:
            if st.button("📊 Analyze", key=f"analyze_quest_{index}", use_container_width=True):
                analyze_quest_results(quest)
    
    with col3:
        if st.button("📝 Log", key=f"log_quest_{index}", use_container_width=True):
            log_quest_slo(quest)
    
    with col4:
        if is_active:
            if st.button("🛑 Stop", key=f"stop_quest_{index}", use_container_width=True):
                if st.warning("Stop this quest?"):
                    stop_quest(quest)
        else:
            if st.button("💾 Save", key=f"save_quest_{index}", use_container_width=True):
                save_quest_template(quest)

def render_template_card(template: Dict[str, Any], index: int):
    """Render quest template card"""
    
    name = template.get('name', 'Unnamed Template')
    persona = template.get('persona', 'Roark')
    cognitive_mode = template.get('cognitive_mode', 'RECON')
    created_at = template.get('created_at', '')
    
    # Parse creation date
    try:
        created_date = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
        date_str = created_date.strftime('%Y-%m-%d')
    except:
        date_str = 'Unknown'
    
    template_card_html = f"""
    <div class="void-card" style="
        padding: 1rem; 
        background: var(--void-medium);
        border: 1px solid var(--border-color);
        border-radius: 8px;
        cursor: pointer;
        transition: all 0.3s ease;
    " onmouseover="
        this.style.borderColor='var(--steel-primary)';
        this.style.transform='translateY(-2px)';
    " onmouseout="
        this.style.borderColor='var(--border-color)';
        this.style.transform='translateY(0)';
    ">
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.5rem;">
            <h4 style="margin: 0; color: var(--text-primary); font-size: 1rem;">{name}</h4>
            <span style="font-size: 0.75rem; color: var(--text-secondary);">{date_str}</span>
        </div>
        <div style="display: flex; gap: 0.5rem; margin-bottom: 0.5rem;">
            <span style="font-size: 0.75rem; background: var(--void-dark); padding: 0.25rem 0.5rem; border-radius: 4px;">
                👤 {persona}
            </span>
            <span style="font-size: 0.75rem; background: var(--void-dark); padding: 0.25rem 0.5rem; border-radius: 4px;">
                🧠 {cognitive_mode}
            </span>
        </div>
    </div>
    """
    
    st.markdown(template_card_html, unsafe_allow_html=True)
    
    # Template actions
    col1, col2 = st.columns(2, gap="small")
    
    with col1:
        if st.button("Load", key=f"load_template_{index}", use_container_width=True):
            load_quest_template(template)
    
    with col2:
        if st.button("Delete", key=f"delete_template_{index}", use_container_width=True):
            delete_quest_template(template)

def start_new_quest():
    """Start a new quest"""
    
    # Quest creation form
    with st.form("new_quest_form"):
        st.markdown("### 🚀 Create New Quest")
        
        col1, col2 = st.columns(2)
        
        with col1:
            target = st.text_input("Target URL/Domain", placeholder="example.com")
            platform = st.selectbox("Platform", ["hackerone", "bugcrowd", "intigriti"])
        
        with col2:
            cognitive_mode = st.selectbox("Cognitive Mode", ["RECON", "ANALYSIS", "MUTATION", "EXPLOIT"])
            estimated_reward = st.number_input("Estimated Reward ($)", min_value=0, value=100)
        
        scope = st.text_area("Scope (one per line)", placeholder="*.example.com\napi.example.com")
        notes = st.text_area("Quest Notes", placeholder="Special instructions or considerations...")
        
        if st.form_submit_button("🎯 Start Quest", use_container_width=True):
            if target and scope:
                # Create new quest
                quest_data = {
                    'title': f"Hunt: {target}",
                    'target': target,
                    'platform': platform,
                    'cognitive_mode': cognitive_mode,
                    'reward': estimated_reward,
                    'scope': scope.split('\n'),
                    'status': 'active',
                    'progress': 0,
                    'start_time': datetime.now().isoformat(),
                    'findings': []
                }
                
                # Add to active quests
                if 'active_scans' not in st.session_state:
                    st.session_state.active_scans = []
                st.session_state.active_scans.append(quest_data)
                
                # Create SLO
                create_slo(
                    meta_type="ACTION",
                    node_type="ACTION", 
                    label="Start New Quest",
                    description=f"Starting {cognitive_mode} mode hunt on {target}",
                    cognitive_mode=cognitive_mode
                )
                
                st.success(f"Quest started: {target}")
                st.rerun()
            else:
                st.error("Please provide target and scope")

def view_quest_details(quest: Dict[str, Any]):
    """View detailed quest information"""
    
    st.markdown(f"### 📋 Quest Details: {quest.get('title', 'Unknown')}")
    
    # Quest details
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Quest Information")
        st.info(f"""
        **Target:** {quest.get('target', 'Unknown')}
        **Platform:** {quest.get('platform', 'Unknown').title()}
        **Status:** {quest.get('status', 'Unknown')}
        **Mode:** {quest.get('cognitive_mode', 'RECON')}
        **Progress:** {quest.get('progress', 0)}%
        """)
    
    with col2:
        st.markdown("#### Statistics")
        st.info(f"""
        **Potential Reward:** ${quest.get('reward', 0):,}
        **Severity:** {quest.get('severity', 'Medium')}
        **Findings:** {len(quest.get('findings', []))}
        **Started:** {quest.get('start_time', 'Unknown')}
        """)
    
    # Scope information
    st.markdown("#### Scope")
    scope = quest.get('scope', [])
    if scope:
        for item in scope:
            st.markdown(f"- {item}")
    else:
        st.info("No scope defined")
    
    # Findings
    st.markdown("#### Findings")
    findings = quest.get('findings', [])
    if findings:
        for i, finding in enumerate(findings):
            with st.expander(f"Finding {i+1}: {finding.get('title', 'Unknown')}"):
                st.markdown(f"**Severity:** {finding.get('severity', 'Unknown')}")
                st.markdown(f"**Description:** {finding.get('description', 'No description')}")
                if finding.get('url'):
                    st.markdown(f"**URL:** {finding['url']}")
    else:
        st.info("No findings yet")

def pause_quest(quest: Dict[str, Any]):
    """Pause an active quest"""
    quest['status'] = 'paused'
    st.success("Quest paused")
    st.rerun()

def analyze_quest_results(quest: Dict[str, Any]):
    """Analyze quest results"""
    st.info("Quest analysis feature coming soon")

def log_quest_slo(quest: Dict[str, Any]):
    """Create SLO log entry for quest"""
    create_slo(
        meta_type="OBSERVATION",
        node_type="OBSERVATION",
        label="Quest Status Check",
        description=f"Quest {quest.get('title', 'Unknown')} status: {quest.get('status', 'Unknown')}"
    )
    st.success("SLO logged")

def stop_quest(quest: Dict[str, Any]):
    """Stop an active quest"""
    quest['status'] = 'stopped'
    st.success("Quest stopped")
    st.rerun()

def save_quest_template(quest: Dict[str, Any]):
    """Save quest as template"""
    template_name = st.text_input("Template Name", value=f"Template: {quest.get('title', 'Unknown')}")
    if template_name:
        from core.state import save_session_template
        template_id = save_session_template(template_name)
        st.success(f"Template saved: {template_name}")
        st.rerun()

def load_quest_template(template: Dict[str, Any]):
    """Load quest template"""
    from core.state import load_session_template
    template_id = template.get('template_id', '')
    if load_session_template(template_id):
        st.success(f"Template loaded: {template.get('name', 'Unknown')}")
        st.rerun()

def delete_quest_template(template: Dict[str, Any]):
    """Delete quest template"""
    if st.warning("Delete this template?"):
        # Remove from session state
        session_templates = st.session_state.get('session_templates', [])
        template_id = template.get('template_id', '')
        st.session_state.session_templates = [t for t in session_templates if t.get('template_id') != template_id]
        st.success("Template deleted")
        st.rerun()

def filter_completed_quests(quests: List[Dict[str, Any]], filter_type: str) -> List[Dict[str, Any]]:
    """Filter completed quests based on criteria"""
    
    if filter_type == "All":
        return quests
    
    now = datetime.now()
    
    filtered = []
    for quest in quests:
        if filter_type == "This Week":
            start_time = datetime.fromisoformat(quest.get('start_time', now.isoformat()).replace('Z', '+00:00'))
            if (now - start_time.replace(tzinfo=None)).days <= 7:
                filtered.append(quest)
        
        elif filter_type == "This Month":
            start_time = datetime.fromisoformat(quest.get('start_time', now.isoformat()).replace('Z', '+00:00'))
            if (now - start_time.replace(tzinfo=None)).days <= 30:
                filtered.append(quest)
        
        elif filter_type == "High Severity":
            if quest.get('severity', '').lower() in ['high', 'critical']:
                filtered.append(quest)
        
        elif filter_type == "Critical":
            if quest.get('severity', '').lower() == 'critical':
                filtered.append(quest)
    
    return filtered

def format_duration(duration: timedelta) -> str:
    """Format duration for display"""
    
    if duration.days > 0:
        return f"{duration.days}d {duration.seconds // 3600}h"
    elif duration.seconds > 3600:
        return f"{duration.seconds // 3600}h {(duration.seconds % 3600) // 60}m"
    elif duration.seconds > 60:
        return f"{duration.seconds // 60}m {duration.seconds % 60}s"
    else:
        return f"{duration.seconds}s"
