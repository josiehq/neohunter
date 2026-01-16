#!/usr/bin/env python3
"""
NeoHunter Interactive Testing Tool
Menu-driven testing interface for NeoHunter components
"""

import os
import sys
import time
import json
import subprocess
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

# Add interface modules to path
sys.path.append(str(Path(__file__).parent))

class InteractiveTester:
    """Interactive testing interface for NeoHunter"""
    
    def __init__(self):
        self.test_suites = {
            "1": {
                "name": "Import Tests",
                "description": "Test module imports and basic functionality",
                "command": "python test_runner.py --type all --verbose",
                "category": "basic"
            },
            "2": {
                "name": "MCP Validator",
                "description": "Test MCP tool connectivity and responses",
                "command": "python mcp_validator.py --verbose",
                "category": "mcp"
            },
            "3": {
                "name": "Widget Tester",
                "description": "Test UI widget rendering and interactions",
                "command": "python widget_tester.py --verbose",
                "category": "widgets"
            },
            "4": {
                "name": "Peripheral Monitor",
                "description": "Test peripheral device monitoring",
                "command": "python peripheral_monitor.py --verbose",
                "category": "peripherals"
            },
            "5": {
                "name": "Full Test Suite",
                "description": "Run comprehensive test suite",
                "command": "python test_runner.py --type all --verbose",
                "category": "comprehensive"
            },
            "6": {
                "name": "Streamlit Demo",
                "description": "Launch Streamlit demo interface",
                "command": "cd interface && streamlit run demo.py",
                "category": "interface"
            },
            "7": {
                "name": "Streamlit Full",
                "description": "Launch full Streamlit interface",
                "command": "cd interface && streamlit run main.py",
                "category": "interface"
            },
            "8": {
                "name": "Component Debug",
                "description": "Debug individual components",
                "command": "python component_debug.py",
                "category": "debug"
            },
            "9": {
                "name": "Quick Validation",
                "description": "Run quick validation test",
                "command": "python quick_test.py",
                "category": "basic"
            },
            "10": {
                "name": "System Status",
                "description": "Check system status and resources",
                "command": "python system_status.py",
                "category": "monitoring"
            }
        }
        
        self.categories = {
            "basic": "Basic functionality tests",
            "mcp": "MCP tool testing",
            "widgets": "UI widget testing", 
            "peripherals": "Peripheral device testing",
            "comprehensive": "Complete test suites",
            "interface": "Interface testing",
            "debug": "Debugging utilities",
            "monitoring": "System monitoring"
        }
        
    def display_header(self):
        """Display test interface header"""
        print("\n" + "=" * 80)
        print("🎯 NeoHunter Interactive Testing Interface")
        print("=" * 80)
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("🧪 Comprehensive testing and validation tools")
        print("=" * 80)
    
    def display_menu(self):
        """Display main menu"""
        print("\n📋 AVAILABLE TESTS:")
        print("-" * 40)
        
        # Group by categories
        for category, description in self.categories.items():
            print(f"\n🔹 {category.upper()}: {description}")
            for key, test in self.test_suites.items():
                if test["category"] == category:
                    print(f"  {key:>2}. {test['name']}")
                    print(f"      {test['description']}")
        
        print("\n" + "-" * 40)
        print("a. Run all tests")
        print("r. System resources check")
        print("c. Clear screen")
        print("q. Quit")
        print("-" * 40)
    
    def get_user_choice(self) -> str:
        """Get user choice from menu"""
        while True:
            try:
                choice = input("\n🎯 Select option: ").strip().lower()
                
                # Validate choice
                valid_choices = list(self.test_suites.keys()) + ['a', 'r', 'c', 'q']
                if choice in valid_choices:
                    return choice
                else:
                    print(f"❌ Invalid choice: {choice}")
                    print(f"Valid options: {', '.join(valid_choices)}")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                sys.exit(0)
            except EOFError:
                print("\n\n👋 Goodbye!")
                sys.exit(0)
    
    def run_test(self, choice: str) -> bool:
        """Run selected test"""
        try:
            if choice == 'a':
                return self.run_all_tests()
            elif choice == 'r':
                return self.check_system_resources()
            elif choice == 'c':
                os.system('clear' if os.name == 'posix' else 'cls')
                return True
            elif choice == 'q':
                print("\n👋 Thank you for using NeoHunter Testing Interface!")
                return False
            else:
                test = self.test_suites[choice]
                return self.execute_test(test)
                
        except KeyboardInterrupt:
            print("\n\n⚠️  Test interrupted by user")
            return True
        except Exception as e:
            print(f"\n❌ Error running test: {e}")
            return True
    
    def execute_test(self, test: Dict[str, Any]) -> bool:
        """Execute a specific test"""
        print(f"\n🚀 Running: {test['name']}")
        print(f"📝 Description: {test['description']}")
        print(f"🔧 Command: {test['command']}")
        print("-" * 60)
        
        start_time = time.time()
        
        try:
            # Execute the command
            result = subprocess.run(
                test['command'],
                shell=True,
                capture_output=False,  # Show real-time output
                timeout=300  # 5 minute timeout
            )
            
            end_time = time.time()
            duration = end_time - start_time
            
            print(f"\n{'✅ SUCCESS' if result.returncode == 0 else '❌ FAILED'}")
            print(f"⏱️  Duration: {duration:.2f} seconds")
            
            # Ask if user wants to continue
            if choice := input("\n🔄 Continue testing? (y/n): ").strip().lower():
                return choice in ['y', 'yes']
            return True
            
        except subprocess.TimeoutExpired:
            print(f"\n⏰ Test timed out after 5 minutes")
            return True
        except Exception as e:
            print(f"\n❌ Test execution failed: {e}")
            return True
    
    def run_all_tests(self) -> bool:
        """Run all available tests"""
        print("\n🚀 Running all tests...")
        print("⏰ This may take several minutes")
        
        all_passed = True
        for key, test in self.test_suites.items():
            print(f"\n{'='*60}")
            print(f"🔄 Test {key}: {test['name']}")
            print(f"{'='*60}")
            
            result = self.execute_test(test)
            if not result:
                break
                
            # Small delay between tests
            time.sleep(2)
        
        return True
    
    def check_system_resources(self) -> bool:
        """Check system resources"""
        print("\n📊 System Resource Check")
        print("-" * 40)
        
        try:
            import psutil
            
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            print(f"💻 CPU Usage: {cpu_percent}%")
            
            # Memory usage
            memory = psutil.virtual_memory()
            print(f"🧠 Memory Usage: {memory.percent}% ({memory.used // 1024 // 1024} MB / {memory.total // 1024 // 1024} MB)")
            
            # Disk usage
            disk = psutil.disk_usage('/')
            print(f"💾 Disk Usage: {disk.percent}% ({disk.used // 1024 // 1024 // 1024} GB / {disk.total // 1024 // 1024 // 1024} GB)")
            
            # Network
            network = psutil.net_io_counters()
            print(f"🌐 Network: {network.bytes_sent} bytes sent, {network.bytes_recv} bytes received")
            
            # Process count
            process_count = len(psutil.pids())
            print(f"⚙️  Active Processes: {process_count}")
            
            # Disk space warnings
            if memory.percent > 90:
                print("⚠️  HIGH MEMORY USAGE!")
            if disk.percent > 90:
                print("⚠️  HIGH DISK USAGE!")
            if cpu_percent > 90:
                print("⚠️  HIGH CPU USAGE!")
                
        except ImportError:
            print("❌ psutil not available - skipping resource check")
        except Exception as e:
            print(f"❌ Error checking resources: {e}")
        
        input("\n🔄 Press Enter to continue...")
        return True
    
    def show_progress(self, current: int, total: int, task: str):
        """Show progress indicator"""
        percent = (current / total) * 100
        bar_length = 30
        filled_length = int(bar_length * current / total)
        bar = '█' * filled_length + '░' * (bar_length - filled_length)
        print(f'\r{task}: |{bar}| {percent:.1f}% ({current}/{total})', end='', flush=True)
        if current == total:
            print()

def main():
    """Main interactive testing interface"""
    print("🎯 NeoHunter Interactive Testing Interface")
    print("Initializing...")
    
    tester = InteractiveTester()
    
    # Main loop
    while True:
        try:
            tester.display_header()
            tester.display_menu()
            choice = tester.get_user_choice()
            
            if not tester.run_test(choice):
                break
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            input("Press Enter to continue...")
    
    print("\n🛑 Testing interface closed.")

if __name__ == "__main__":
    main()
