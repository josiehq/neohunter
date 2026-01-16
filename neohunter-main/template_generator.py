#!/usr/bin/env python3
"""
NeoHunter Template Generator
Creates new project templates for ~/DEV/JOSIE reuse
"""

import os
import sys
import json
import shutil
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import yaml

class TemplateGenerator:
    """Template generator for NeoHunter projects"""
    
    def __init__(self, template_dir: str = "templates"):
        self.template_dir = Path(template_dir)
        self.templates = {
            "security_scanner": {
                "name": "Security Scanner",
                "description": "Automated vulnerability scanning platform",
                "components": ["scanner", "reporter", "dashboard"],
                "theme": "indigo_steel",
                "features": ["automated_scanning", "report_generation", "api_integration"]
            },
            "bug_bounty_hunter": {
                "name": "Bug Bounty Hunter",
                "description": "Intelligent bug bounty hunting assistant",
                "components": ["reconnaissance", "exploitation", "reporting"],
                "theme": "indigo_steel",
                "features": ["target_enumeration", "vulnerability_discovery", "proof_of_concept"]
            },
            "pentest_framework": {
                "name": "Penetration Testing Framework",
                "description": "Comprehensive penetration testing toolkit",
                "components": ["scanning", "exploitation", "post_exploitation"],
                "theme": "indigo_steel", 
                "features": ["network_discovery", "exploit_development", "reporting"]
            },
            "threat_intelligence": {
                "name": "Threat Intelligence Platform",
                "description": "Real-time threat monitoring and analysis",
                "components": ["data_collection", "analysis", "alerting"],
                "theme": "indigo_steel",
                "features": ["threat_feeds", "indicator_analysis", "automated_alerts"]
            }
        }
    
    def list_templates(self) -> None:
        """List available templates"""
        print("📋 Available Templates:")
        print("=" * 50)
        
        for template_id, template in self.templates.items():
            print(f"\n🔹 {template_id}")
            print(f"   Name: {template['name']}")
            print(f"   Description: {template['description']}")
            print(f"   Components: {', '.join(template['components'])}")
            print(f"   Features: {', '.join(template['features'])}")
    
    def generate_template(self, template_id: str, project_path: str, 
                         project_name: str = None, custom_config: Dict[str, Any] = None) -> bool:
        """Generate a new project from template"""
        if template_id not in self.templates:
            print(f"❌ Unknown template: {template_id}")
            print(f"Available templates: {list(self.templates.keys())}")
            return False
        
        template = self.templates[template_id]
        project_dir = Path(project_path)
        
        # Set default project name if not provided
        if not project_name:
            project_name = template_id.replace('_', '-')
        
        print(f"🚀 Generating template: {template['name']}")
        print(f"📁 Project path: {project_dir}")
        print(f"🏷️  Project name: {project_name}")
        
        try:
            # Create project directory
            project_dir.mkdir(parents=True, exist_ok=True)
            
            # Copy base NeoHunter interface structure
            self._copy_base_structure(project_dir)
            
            # Customize template-specific files
            self._customize_template_files(project_dir, template, project_name, custom_config)
            
            # Generate configuration files
            self._generate_config_files(project_dir, template, project_name, custom_config)
            
            # Create project documentation
            self._generate_documentation(project_dir, template, project_name)
            
            # Set permissions
            self._set_permissions(project_dir)
            
            print(f"\n✅ Template generated successfully!")
            print(f"📁 Project location: {project_dir}")
            print(f"🎯 Next steps:")
            print(f"   1. cd {project_dir}")
            print(f"   2. ./setup.sh")
            print(f"   3. ./start.sh")
            
            return True
            
        except Exception as e:
            print(f"❌ Error generating template: {e}")
            # Clean up on failure
            if project_dir.exists():
                shutil.rmtree(project_dir)
            return False
    
    def _copy_base_structure(self, project_dir: Path) -> None:
        """Copy base NeoHunter interface structure"""
        source_dir = Path(__file__).parent / "interface"
        target_dir = project_dir / "interface"
        
        if source_dir.exists():
            print("📦 Copying base interface structure...")
            shutil.copytree(source_dir, target_dir, dirs_exist_ok=True)
        else:
            print("⚠️  Base interface directory not found, creating minimal structure...")
            self._create_minimal_structure(target_dir)
    
    def _create_minimal_structure(self, target_dir: Path) -> None:
        """Create minimal interface structure"""
        target_dir.mkdir(parents=True, exist_ok=True)
        
        # Create basic directories
        dirs = [
            "core",
            "components/hud",
            "components/sidebar", 
            "components/workspace",
            "components/dialogue",
            "styles",
            "assets"
        ]
        
        for dir_path in dirs:
            (target_dir / dir_path).mkdir(parents=True, exist_ok=True)
            
            # Add __init__.py files for Python packages
            if dir_path.startswith("components") or dir_path == "core" or dir_path == "styles":
                (target_dir / dir_path / "__init__.py").touch()
    
    def _customize_template_files(self, project_dir: Path, template: Dict[str, Any], 
                                 project_name: str, custom_config: Dict[str, Any] = None) -> None:
        """Customize template-specific files"""
        print("🎨 Customizing template files...")
        
        # Update main.py
        self._update_main_file(project_dir, template, project_name)
        
        # Update configuration files
        self._update_config_files(project_dir, template, project_name, custom_config)
        
        # Update theme files
        self._update_theme_files(project_dir, template)
        
        # Update README
        self._update_readme(project_dir, template, project_name)
    
    def _update_main_file(self, project_dir: Path, template: Dict[str, Any], project_name: str) -> None:
        """Update main.py with project-specific content"""
        main_file = project_dir / "interface" / "main.py"
        
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
            
            # Replace project-specific strings
            content = content.replace("NeoHunter", project_name.title())
            content = content.replace("neohunter", project_name.lower())
            content = content.replace("Elite Bug Bounty Agent", template['description'])
            
            with open(main_file, 'w') as f:
                f.write(content)
    
    def _update_config_files(self, project_dir: Path, template: Dict[str, Any], 
                           project_name: str, custom_config: Dict[str, Any] = None) -> None:
        """Update configuration files"""
        config_file = project_dir / "config.yaml"
        
        config_data = {
            "project": {
                "name": project_name,
                "description": template['description'],
                "version": "1.0.0",
                "created": datetime.now().isoformat()
            },
            "template": {
                "type": template['name'],
                "components": template['components'],
                "features": template['features'],
                "theme": template['theme']
            },
            "interface": {
                "theme": template['theme'],
                "animations_enabled": True,
                "debug_mode": False
            },
            "components": {},
            "features": {}
        }
        
        # Add component-specific configurations
        for component in template['components']:
            config_data['components'][component] = {
                "enabled": True,
                "auto_start": True,
                "settings": {}
            }
        
        # Add feature-specific configurations  
        for feature in template['features']:
            config_data['features'][feature] = {
                "enabled": True,
                "priority": "medium"
            }
        
        # Merge custom configuration if provided
        if custom_config:
            self._merge_config(config_data, custom_config)
        
        # Write configuration file
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f, default_flow_style=False, indent=2)
    
    def _merge_config(self, base_config: Dict[str, Any], custom_config: Dict[str, Any]) -> None:
        """Merge custom configuration into base configuration"""
        for key, value in custom_config.items():
            if key in base_config and isinstance(base_config[key], dict) and isinstance(value, dict):
                self._merge_config(base_config[key], value)
            else:
                base_config[key] = value
    
    def _update_theme_files(self, project_dir: Path, template: Dict[str, Any]) -> None:
        """Update theme files"""
        # Theme customization would go here
        # For now, just ensure the indigo steel theme is applied
        pass
    
    def _update_readme(self, project_dir: Path, template: Dict[str, Any], project_name: str) -> None:
        """Update README with project-specific content"""
        readme_file = project_dir / "README.md"
        
        readme_content = f"""# {project_name.title()}

{template['description']}

## 🚀 Quick Start

```bash
# Install dependencies
./setup.sh

# Start the application
./start.sh

# Run tests
./run_tests.sh
```

## 📋 Template Details

- **Template Type**: {template['name']}
- **Components**: {', '.join(template['components'])}
- **Features**: {', '.join(template['features'])}
- **Theme**: {template['theme']}

## 🏗️ Architecture

This project is based on the NeoHunter interface template with the following structure:

```
{project_name}/
├── interface/           # Streamlit interface
├── config.yaml         # Project configuration  
├── setup.sh            # Installation script
├── start.sh            # Start script
└── README.md           # This file
```

## 🧪 Testing

Run the interactive testing interface:

```bash
python interactive_test.py
```

## 📚 Documentation

- [NeoHunter Documentation](https://github.com/neohunter/docs)
- [Template Customization Guide](docs/template_guide.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `./run_tests.sh`
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

---

Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} using NeoHunter Template Generator.
"""
        
        with open(readme_file, 'w') as f:
            f.write(readme_content)
    
    def _generate_config_files(self, project_dir: Path, template: Dict[str, Any], 
                              project_name: str, custom_config: Dict[str, Any] = None) -> None:
        """Generate additional configuration files"""
        # Generate systemd service file
        service_file = project_dir / f"{project_name}.service"
        with open(service_file, 'w') as f:
            f.write(f"""[Unit]
Description={template['description']}
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory={project_dir}
Environment=PATH={project_dir}/venv/bin
ExecStart={project_dir}/venv/bin/python -m streamlit run interface/main.py --server.port 8501 --server.address 0.0.0.0
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
""")
        
        # Generate requirements.txt if it doesn't exist
        req_file = project_dir / "requirements.txt"
        if not req_file.exists():
            with open(req_file, 'w') as f:
                f.write("""streamlit
requests
websocket-client
plotly
pandas
numpy
psutil
pyyaml
""")
    
    def _generate_documentation(self, project_dir: Path, template: Dict[str, Any], project_name: str) -> None:
        """Generate project documentation"""
        docs_dir = project_dir / "docs"
        docs_dir.mkdir(exist_ok=True)
        
        # Generate template guide
        guide_file = docs_dir / "template_guide.md"
        with open(guide_file, 'w') as f:
            f.write(f"""# {project_name.title()} Template Guide

## Customization

This project was generated from the {template['name']} template.

### Components

The following components are included:

{chr(10).join(f"- {component}" for component in template['components'])}

### Features

The following features are enabled:

{chr(10).join(f"- {feature}" for feature in template['features'])}

## Development

### Adding New Components

1. Create component file in `interface/components/`
2. Add __init__.py if needed
3. Import in main.py
4. Update configuration in config.yaml

### Modifying Theme

1. Edit `interface/core/theme.py`
2. Update CSS variables
3. Test with `./run_tests.sh --type widgets`

## Deployment

See the main README.md for deployment instructions.
""")
    
    def _set_permissions(self, project_dir: Path) -> None:
        """Set appropriate file permissions"""
        # Make shell scripts executable
        for script in project_dir.glob("*.sh"):
            script.chmod(0o755)

def main():
    """Main entry point for template generator"""
    parser = argparse.ArgumentParser(description="NeoHunter Template Generator")
    parser.add_argument("--list", "-l", action="store_true", help="List available templates")
    parser.add_argument("--template", "-t", help="Template to use")
    parser.add_argument("--output", "-o", help="Output directory for new project")
    parser.add_argument("--name", "-n", help="Project name")
    parser.add_argument("--config", "-c", help="Custom configuration file (YAML)")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    generator = TemplateGenerator()
    
    if args.list:
        generator.list_templates()
        return 0
    
    if not args.template or not args.output:
        print("❌ Template and output directory are required")
        print("Use --help for usage information")
        return 1
    
    # Load custom configuration if provided
    custom_config = None
    if args.config:
        try:
            with open(args.config, 'r') as f:
                custom_config = yaml.safe_load(f)
        except Exception as e:
            print(f"❌ Error loading custom config: {e}")
            return 1
    
    # Generate the template
    success = generator.generate_template(
        args.template, 
        args.output, 
        args.name, 
        custom_config
    )
    
    return 0 if success else 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
