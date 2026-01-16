# NeoHunter GUI Implementation Plan
## "Indigo Gradient Steel" Theme

### Project Understanding
NeoHunter is a sophisticated bug bounty hunting agent with:
- Go backend orchestrator and API server
- Python cognitive layer with MetaGPT-style agents
- Streamlit GUI with persona system (Roark/Josie)
- SLO (Standardized Logic Object) turn-based reasoning
- JobHunter subprocess for automatic bug bounty applications
- Gamification with XP tracking per tool
- Terminal integration and canvas visualization

### Visual Style: "Indigo Gradient Steel"
- **Primary**: Indigo (#4B0082) to Steel (#4682B4) gradients
- **Background**: Deep void (#0a0a0a) with steel accents
- **Single Unified Theme**: Consistent indigo gradient steel aesthetic throughout
- **Animation Philosophy**: Subtle yet powerful, like moving a chess piece
  - Smooth transitions for all UI state changes
  - Chess piece-like click feedback (solid, precise, satisfying)
  - Window animations that feel weighty but fluid
  - No jarring movements - everything flows with purpose

### Implementation Phases

#### Phase 1: Core Infrastructure
1. **Streamlit Configuration**
   - Page config with custom theme
   - Session state management
   - WebSocket connection setup for real-time updates

2. **Base Theme System**
   - CSS injection engine for dynamic theming
   - Responsive grid layout
   - Typography system (JetBrains Mono + Inter)

3. **API Bridge**
   - Connection to Go backend (/api endpoints)
   - WebSocket support for real-time SLO updates
   - Error handling and reconnection logic

#### Phase 2: HUD (Heads-Up Display)
4. **Top Bar Components**
   - Scope Guardian Indicator (chess piece-style pulsing shield)
   - Cognitive Mode Selector (smooth radial menu with chess-like precision)
   - Persona Indicator (single avatar with subtle state changes)
   - Pomodoro Timer (30m-8h options with smooth countdown animations)
   - Resource Monitor (goroutines, memory, tokens with live updating)
   - Active OCR Status Light (gentle breathing animation)
   - Token Usage Ticker (smooth rolling number effect)

#### Phase 3: Mission Control (Sidebar)
5. **Left Sidebar - Toolbelt**
   - Bounty Inbox (Kanban/List view)
   - MCP Tool Rack (status indicators)
   - File Browser integration
   - Hunter's Pulse (browser subprocess widget)

#### Phase 4: Workspace (Center Stage)
6. **Main Tabs**
   - Tab A: Quest Log (bounty management)
   - Tab B: Terminal (xterm.js integration)
   - Tab C: Canvas (SLO logic tree visualization)
   - Tab D: Blank Chat (distraction-free interface)

7. **SLO Canvas**
   - Real-time node graph visualization
   - Turn-based logic tree rendering
   - Interactive decision nodes
   - Color-coded by cognitive mode

#### Phase 5: Dialogue System
8. **Right Panel/Overlay**
   - Co-pilot chat interface
   - Context-aware suggestions
   - Tutorial overlays (novice mode)
   - Memory attachment system (NotebookLM style)

#### Phase 6: Advanced Features
9. **Gamification**
   - XP bars per MCP tool
   - Achievement badges
   - Tool mastery tracking
   - Profile widget

10. **Security Features**
    - Fresh shell protocol (ephemeral terminals)
    - Safety contract integration
    - Scope validation displays
    - Audit trail visualization

#### Phase 7: Template Optimization
11. **Extensibility**
    - Plugin architecture for new tools
    - Configurable cognitive modes
    - Theme customization system
    - Component library for reuse

### Technical Architecture
- **Frontend**: Streamlit with custom CSS/JavaScript
- **State Management**: Streamlit session state + custom state manager
- **Real-time Updates**: WebSocket connections for SLO stream
- **Terminal**: xterm.js integration
- **Visualization**: Custom Canvas with node graph rendering
- **Styling**: Dynamic CSS injection with gradient themes

### File Structure
```
interface/
├── main.py                     # Entry point with persona selection
├── core/
│   ├── api.py                 # Backend communication
│   ├── state.py               # State management
│   ├── theme.py               # Dynamic theming engine
│   └── gamification.py        # XP/achievement logic
├── components/
│   ├── hud/                   # Top bar components
│   ├── sidebar/               # Mission control
│   ├── workspace/             # Main tabs and canvas
│   ├── dialogue/              # Chat and overlays
│   └── peripherals/           # Hunter's pulse, etc.
├── modules/
│   ├── slo_canvas/            # Logic tree visualization
│   └── xterm_terminal/        # Terminal integration
├── styles/
│   ├── base.css              # Grid and layout
│   ├── roark.css             # Architectural theme
│   ├── josie.css             # Hacker-kinetic theme
│   └── indigo_steel.css      # New gradient theme
└── assets/                   # Icons, sounds, avatars
```

### Success Criteria
- [ ] Persona selection and theme switching
- [ ] Real-time SLO visualization on Canvas
- [ ] Functional terminal with xterm.js
- [ ] Hunter's Pulse browser subprocess widget
- [ ] Gamification with XP tracking
- [ ] Memory attachment system
- [ ] Responsive "indigo gradient steel" design
- [ ] Template-ready architecture for ~/DEV/JOSIE projects

### Next Steps
1. Confirm plan with user
2. Start with Phase 1 (Core Infrastructure)
3. Implement the "indigo gradient steel" theme system
4. Build the persona selection flow
5. Create the basic HUD and sidebar structure

Ready to proceed with implementation!
