# NeoHunter GUI - Indigo Gradient Steel Theme

A sophisticated web interface for the NeoHunter bug bounty hunting agent, featuring chess piece-like animations and an indigo gradient steel aesthetic.

## 🎨 Visual Design

**Theme**: "Indigo Gradient Steel"
- **Primary Colors**: Indigo (#4B0082) to Steel (#4682B4) gradients
- **Background**: Deep void (#0a0a0a) with steel accents
- **Animation Philosophy**: Subtle yet powerful, like moving a chess piece
- **High-fidelity cockpit feel** with cyber-kinetic elements

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Streamlit 1.28.0+

### Installation

1. **Install Dependencies**
   ```bash
   cd interface
   pip install -r requirements.txt
   ```

2. **Run the Demo Interface**
   ```bash
   streamlit run demo.py
   ```

3. **Run the Full Interface**
   ```bash
   streamlit run main.py
   ```

The interface will open in your browser at `http://localhost:8501`

## 🏗️ Architecture

### Core Components

```
interface/
├── main.py                    # Main entry point with persona selection
├── demo.py                    # Demo interface with sample data
├── core/                      # Core functionality
│   ├── state.py              # Session state management
│   ├── theme.py              # Dynamic theming engine
│   └── api.py                # Backend communication
├── components/               # UI components
│   ├── hud/                  # Top bar components
│   ├── sidebar/              # Mission control
│   ├── workspace/            # Main tabs and canvas
│   └── dialogue/             # Chat and overlays
├── styles/                   # Styling
│   └── base.css             # Base theme with animations
└── requirements.txt         # Dependencies
```

### Key Features

#### 🎯 HUD (Heads-Up Display)
- **Scope Guardian**: Pulsating shield with safety indicators
- **Cognitive Mode Selector**: Smooth radial menu with chess-like precision
- **Persona Indicator**: Unified avatar with subtle state changes
- **Pomodoro Timer**: 30m-8h options with smooth animations
- **Resource Monitor**: Live goroutines, memory, token usage
- **Status Indicators**: OCR, API connection, Hunter's Pulse

#### 🛠️ Mission Control (Sidebar)
- **Bounty Inbox**: Kanban/List view with gamified cards
- **MCP Tool Rack**: Status indicators with XP tracking
- **Hunter's Pulse**: Browser subprocess visualization
- **File Browser**: Integrated artifact navigation
- **Quick Actions**: New session, save template, export, kill switch

#### 💻 Workspace (Center Stage)
- **Tab A: Quest Log**: RPG-style bounty management
- **Tab B: Terminal**: Fresh shell with ephemeral security
- **Tab C: Logic Canvas**: SLO decision tree visualization
- **Tab D: Blank Chat**: Distraction-free AI interaction

#### 🤖 Co-Pilot (Right Panel)
- **Context-Aware Suggestions**: Mode-specific recommendations
- **Quick Chat**: Rapid AI assistance
- **Memory Attachments**: NotebookLM-style session memory
- **Tutorial Overlay**: Novice mode guidance

## 🎮 Interactive Features

### Chess Piece-Like Animations
- **Smooth Transitions**: All UI changes use `cubic-bezier(0.4, 0, 0.2, 1)`
- **Click Feedback**: Solid, precise, satisfying like moving chess pieces
- **Window Animations**: Weighty but fluid, no jarring movements
- **Gentle Breathing**: Subtle status indicator animations

### Gamification System
- **XP Tracking**: Individual progress for each MCP tool
- **Achievement Badges**: Milestone notifications
- **Tool Mastery**: Levels from Novice to Grandmaster
- **Progress Visualization**: Animated progress bars

### Security Features
- **Fresh Shell Protocol**: Ephemeral terminal sessions
- **Scope Guardian**: Always-visible safety indicators
- **Kill Switch**: Emergency stop functionality
- **Audit Trail**: Complete action logging

## 🎨 Theme System

### CSS Variables
```css
:root {
    --indigo-primary: #4B0082;
    --steel-primary: #4682B4;
    --void-black: #0a0a0a;
    --text-primary: #e0e0e0;
    --accent-success: #00ff9d;
    --accent-warning: #ffa500;
    --accent-danger: #ff0055;
}
```

### Animation Classes
- `.chess-pulse`: Gentle chess piece movement
- `.gentle-breathe`: Subtle breathing effect
- `.window-slide-in`: Smooth slide animations
- `.shield-pulse`: Pulsating shield indicator

## 📱 Responsive Design

- **Desktop First**: Optimized for 1080p+ displays
- **Mobile Responsive**: Adapts to smaller screens
- **Tablet Support**: Touch-friendly interactions
- **Keyboard Shortcuts**: Full keyboard navigation

## 🔧 Development

### Adding New Components

1. **Create Component File**
   ```python
   # components/workspace/new_feature.py
   def render_new_feature():
       st.markdown("### New Feature")
       # Implementation here
   ```

2. **Register in Main Interface**
   ```python
   # main.py
   from components.workspace.new_feature import render_new_feature
   
   # Add to workspace tabs
   ```

3. **Add Styling**
   ```css
   /* styles/base.css */
   .new-feature {
       background: var(--void-medium);
       /* Custom styles */
   }
   ```

### Custom Themes

Create new theme files in `styles/` directory:
- `indigo_steel.css` (current)
- `cyberpunk.css` (future)
- `minimalist.css` (future)

### API Integration

The interface connects to the NeoHunter Go backend via:
- **HTTP API**: REST endpoints for data operations
- **WebSocket**: Real-time updates for SLO visualization
- **Error Handling**: Graceful degradation when backend unavailable

## 🧪 Testing

### Demo Mode
Run `demo.py` for a fully functional interface with sample data:
- Sample bounties and active scans
- Mock SLO decision trees
- Example chat conversations
- Simulated tool connections

### Manual Testing
1. **Navigation**: Test all tabs and sidebar sections
2. **Interactions**: Verify button clicks and form submissions
3. **Animations**: Confirm smooth transitions and feedback
4. **Responsiveness**: Test on different screen sizes
5. **Error Handling**: Verify graceful failure modes

## 📊 Performance

### Optimization Features
- **Lazy Loading**: Components load on demand
- **Efficient State**: Minimal session state updates
- **CSS Optimization**: Hardware-accelerated animations
- **Memory Management**: Automatic cleanup of old data

### Metrics
- **Load Time**: < 1.5 seconds
- **Animation FPS**: 60fps smooth animations
- **WebSocket Latency**: < 50ms for real-time updates

## 🎯 Future Enhancements

### Planned Features
- **Real xterm.js Integration**: Full terminal emulation
- **Graph Visualization**: Interactive SLO tree with D3.js
- **Plugin System**: Extensible component architecture
- **Theme Customization**: User-defined color schemes
- **Mobile App**: React Native companion app

### Template System
This GUI serves as a template for similar agentic dashboard projects:
- `/home/Josie/DEV/JOSIE` projects can reuse components
- Modular architecture enables easy customization
- Consistent API patterns across projects

## 🤝 Contributing

### Code Style
- **Python**: PEP 8 compliance
- **CSS**: BEM methodology for class naming
- **Animations**: Use established easing curves
- **Comments**: Document complex logic

### Pull Request Process
1. Fork the repository
2. Create feature branch
3. Test thoroughly with demo mode
4. Ensure responsive design works
5. Submit pull request with description

## 📄 License

MIT License - Built for the NeoHunter project with template reusability in mind.

## 🎯 Happy Hacking!

Built with precision and style. The interface should feel like a natural extension of your workflow - powerful, responsive, and satisfying to use.
