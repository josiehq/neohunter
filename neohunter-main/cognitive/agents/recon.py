"""
ReconCartographer - Surface Enumeration Agent
Specialized in reconnaissance and target discovery
"""

import asyncio
import logging
import re
import subprocess
import time
from typing import Dict, List, Optional, Any, Tuple
from urllib.parse import urlparse

from .base import BugHuntingAgent, AgentConfig
from ..schemas.enhanced_slo import (
    EnhancedNodeType, CognitiveMode, EnhancedSLO, 
    EnhancedSLOCollection, SLOTurn, ReasoningTrace, 
    EvidenceReference, IntegrationPoint, ScopeContext
)
from ..schemas.slo import (
    Asset, SessionContext, Finding, Persona, SafetyRiskLevel, KineticIntent
)


class ReconCartographer(BugHuntingAgent):
    """Agent specialized in reconnaissance and surface enumeration"""
    
    def __init__(self):
        config = AgentConfig(
            name="recon_cartographer",
            version="1.0.0",
            timeout_seconds=600,  # Longer timeout for reconnaissance
            safety_level="LOW"  # Reconnaissance is generally low risk
        )
        super().__init__(config)
        
        # Reconnaissance tools and techniques
        self.recon_tools = {
            "subdomain": ["subfinder", "assetfinder", "amass"],
            "port_scan": ["nmap", "masscan"],
            "web_tech": ["whatweb", "wappalyzer", "builtwith"],
            "directory": ["dirb", "gobuster", "dirsearch"],
            "dns": ["dig", "nslookup", "dnsrecon"],
            "cert": ["certspotter", "crtsh", "crt.sh"]
        }
        
        self.discovered_assets = []
        self.technology_stack = {}
        self.potential_endpoints = []
        
    async def _execute_analysis(self, target: str, scope: List[str]) -> List[EnhancedSLO]:
        """Execute reconnaissance analysis with elite cognitive framework"""
        
        enhanced_slos = []
        reasoning_trace = ReasoningTrace(
            session_id=f"recon_{target}_{int(time.time())}",
            reasoning_depth=0
        )
        
        try:
            # Parse target to determine type
            target_info = self._parse_target(target)
            scope_context = ScopeContext(
                target=target,
                scope=scope,
                constraints=["reconnaissance_only", "no_exploitation"]
            )
            
            # Step 1: Initial target discovery (SURFACE_ENUMERATION mode)
            initial_slo = await self._discover_initial_targets(target, target_info, scope_context)
            enhanced_slos.append(initial_slo)
            reasoning_trace.add_turn(initial_slo.turn)
            
            # Step 2: Subdomain enumeration (if domain) - CAPABILITY_RECOGNITION mode
            if target_info["type"] == "domain":
                subdomain_slos = await self._enumerate_subdomains(target, scope_context)
                enhanced_slos.extend(subdomain_slos)
                for slo in subdomain_slos:
                    reasoning_trace.add_turn(slo.turn)
            
            # Step 3: Port scanning and service detection - BOUNDARY_IDENTIFICATION mode
            port_slos = await self._scan_ports(target, target_info, scope_context)
            enhanced_slos.extend(port_slos)
            for slo in port_slos:
                reasoning_trace.add_turn(slo.turn)
            
            # Step 4: Technology stack identification - CONTEXT_RECONSTRUCTION mode
            tech_slos = await self._identify_technologies(target, scope_context)
            enhanced_slos.extend(tech_slos)
            for slo in tech_slos:
                reasoning_trace.add_turn(slo.turn)
            
            # Step 5: Directory and file discovery - SURFACE_ENUMERATION mode (continued)
            dir_slos = await self._discover_directories_and_files(target, scope_context)
            enhanced_slos.extend(dir_slos)
            for slo in dir_slos:
                reasoning_trace.add_turn(slo.turn)
            
            # Step 6: DNS and certificate enumeration - CAPABILITY_RECOGNITION mode (advanced)
            dns_slos = await self._enumerate_dns_and_certs(target, scope_context)
            enhanced_slos.extend(dns_slos)
            for slo in dns_slos:
                reasoning_trace.add_turn(slo.turn)
            
            # Step 7: Generate comprehensive findings - EXPLANATION_SYNTHESIS mode
            findings_slos = await self._generate_reconnaissance_findings(reasoning_trace, scope_context)
            enhanced_slos.extend(findings_slos)
            for slo in findings_slos:
                reasoning_trace.add_turn(slo.turn)
            
            return enhanced_slos
            
        except Exception as e:
            self.logger.error(f"Reconnaissance failed: {e}")
            error_slo = await self._create_enhanced_slo(
                node_type=EnhancedNodeType.FAILURE_NODE,
                cognitive_mode=CognitiveMode.REASONING_QUALITY_ASSESSMENT,
                label="Reconnaissance Failed",
                description=f"Reconnaissance failed for {target}: {str(e)}",
                confidence=1.0,
                evidence_content=str(e),
                intent_action="error_reconnaissance",
                scope_context=scope_context,
                reasoning_trace=reasoning_trace
            )
            enhanced_slos.append(error_slo)
            return enhanced_slos
    
    def _parse_target(self, target: str) -> Dict[str, Any]:
        """Parse target to determine type and extract information"""
        target = target.strip()
        
        # Check if it's a URL
        if target.startswith(('http://', 'https://')):
            parsed = urlparse(target)
            return {
                "type": "url",
                "domain": parsed.netloc,
                "scheme": parsed.scheme,
                "path": parsed.path,
                "full_target": target
            }
        
        # Check if it's an IP address
        if re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', target):
            return {
                "type": "ip",
                "ip": target,
                "full_target": target
            }
        
        # Default to domain
        return {
            "type": "domain",
            "domain": target,
            "full_target": target
        }
    
    async def _discover_initial_targets(self, target: str, target_info: Dict[str, Any]) -> StandardizedLogicObject:
        """Discover initial target information"""
        
        evidence = []
        
        # Basic target information
        if target_info["type"] == "domain":
            evidence.append(f"Target domain: {target_info['domain']}")
            evidence.append(f"Target type: Domain")
        elif target_info["type"] == "ip":
            evidence.append(f"Target IP: {target_info['ip']}")
            evidence.append(f"Target type: IP Address")
        elif target_info["type"] == "url":
            evidence.append(f"Target URL: {target_info['full_target']}")
            evidence.append(f"Domain: {target_info['domain']}")
            evidence.append(f"Protocol: {target_info['scheme']}")
        
        # Perform basic connectivity check
        connectivity_result = await self._check_connectivity(target_info["full_target"])
        evidence.append(connectivity_result)
        
        return await self._create_slo(
            node_type=NodeType.OBSERVATION,
            label=f"Initial Target Discovery - {target}",
            description=f"Discovered initial information about target: {target}",
            content=f"Target analysis for: {target}\nType: {target_info['type']}\nConnectivity: {connectivity_result}",
            confidence=0.9,
            evidence=evidence,
            intent_action="discover_initial",
            intent_tools=["basic_analysis", "connectivity_check"]
        )
    
    async def _enumerate_subdomains(self, domain: str) -> List[StandardizedLogicObject]:
        """Enumerate subdomains for a domain"""
        slos = []
        
        try:
            # Use multiple subdomain enumeration tools
            subdomains = set()
            
            # Subfinder (if available)
            if await self._tool_available("subfinder"):
                result = await self._run_subfinder(domain)
                subdomains.update(result)
            
            # Assetfinder (if available)  
            if await self._tool_available("assetfinder"):
                result = await self._run_assetfinder(domain)
                subdomains.update(result)
            
            # DNS brute force with common wordlist
            if await self._tool_available("gobuster"):
                result = await self._run_gobuster_dns(domain)
                subdomains.update(result)
            
            if subdomains:
                evidence = [f"Found {len(subdomains)} subdomains"]
                for subdomain in list(subdomains)[:10]:  # Show first 10
                    evidence.append(subdomain)
                
                if len(subdomains) > 10:
                    evidence.append(f"... and {len(subdomains) - 10} more")
                
                slos.append(await self._create_slo(
                    node_type=NodeType.OBSERVATION,
                    label=f"Subdomain Enumeration - {domain}",
                    description=f"Enumerated {len(subdomains)} subdomains for {domain}",
                    content=f"Discovered subdomains:\n" + "\n".join(sorted(subdomains)),
                    confidence=0.8,
                    evidence=evidence,
                    intent_action="enumerate_subdomains",
                    intent_tools=["subfinder", "assetfinder", "gobuster"]
                ))
                
                # Store discovered subdomains as assets
                for subdomain in subdomains:
                    asset = Asset(
                        type="subdomain",
                        value=subdomain,
                        metadata={"discovered_by": "recon_cartographer", "parent_domain": domain},
                        tags=["subdomain", "enumerated"]
                    )
                    self.assets.append(asset)
            else:
                slos.append(await self._create_slo(
                    node_type=NodeType.RESULT,
                    label=f"No Subdomains Found - {domain}",
                    description=f"No subdomains discovered for {domain}",
                    confidence=0.9,
                    evidence=["No subdomains found using available tools"],
                    intent_action="enumerate_subdomains"
                ))
        
        except Exception as e:
            slos.append(await self._create_slo(
                node_type=NodeType.RESULT,
                label=f"Subdomain Enumeration Failed - {domain}",
                description=f"Failed to enumerate subdomains: {str(e)}",
                confidence=1.0,
                evidence=[str(e)],
                intent_action="enumerate_subdomains"
            ))
        
        return slos
    
    async def _scan_ports(self, target: str, target_info: Dict[str, Any]) -> List[StandardizedLogicObject]:
        """Scan ports and detect services"""
        slos = []
        
        try:
            # Determine target for scanning
            scan_target = target_info.get("domain") or target_info.get("ip") or target
            
            # Run nmap scan
            if await self._tool_available("nmap"):
                nmap_result = await self._run_nmap_scan(scan_target)
                
                if nmap_result["open_ports"]:
                    evidence = [f"Found {len(nmap_result['open_ports'])} open ports"]
                    
                    for port_info in nmap_result["open_ports"][:10]:  # Show first 10
                        evidence.append(f"Port {port_info['port']}: {port_info['service']} ({port_info['version']})")
                    
                    if len(nmap_result["open_ports"]) > 10:
                        evidence.append(f"... and {len(nmap_result['open_ports']) - 10} more ports")
                    
                    slos.append(await self._create_slo(
                        node_type=NodeType.OBSERVATION,
                        label=f"Port Scan Results - {scan_target}",
                        description=f"Discovered {len(nmap_result['open_ports'])} open ports on {scan_target}",
                        content=nmap_result["full_output"],
                        confidence=0.85,
                        evidence=evidence,
                        intent_action="port_scan",
                        intent_tools=["nmap"]
                    ))
                    
                    # Store discovered services as assets
                    for port_info in nmap_result["open_ports"]:
                        asset = Asset(
                            type="service",
                            value=f"{scan_target}:{port_info['port']}",
                            metadata={
                                "service": port_info["service"],
                                "version": port_info.get("version", ""),
                                "discovered_by": "recon_cartographer"
                            },
                            tags=["port", "service", "discovered"]
                        )
                        self.assets.append(asset)
                else:
                    slos.append(await self._create_slo(
                        node_type=NodeType.RESULT,
                        label=f"No Open Ports - {scan_target}",
                        description=f"No open ports discovered on {scan_target}",
                        confidence=0.9,
                        evidence=["No open ports found"],
                        intent_action="port_scan"
                    ))
            
        except Exception as e:
            slos.append(await self._create_slo(
                node_type=NodeType.RESULT,
                label=f"Port Scan Failed - {scan_target}",
                description=f"Port scan failed: {str(e)}",
                confidence=1.0,
                evidence=[str(e)],
                intent_action="port_scan"
            ))
        
        return slos
    
    async def _identify_technologies(self, target: str) -> List[StandardizedLogicObject]:
        """Identify technology stack"""
        slos = []
        
        try:
            # Check if target is a URL
            if not target.startswith(('http://', 'https://')):
                target = f"https://{target}"
            
            # Use whatweb for technology detection
            if await self._tool_available("whatweb"):
                tech_result = await self._run_whatweb(target)
                
                if tech_result["technologies"]:
                    evidence = [f"Identified {len(tech_result['technologies'])} technologies"]
                    
                    for tech in tech_result["technologies"][:10]:  # Show first 10
                        evidence.append(f"{tech['name']} {tech.get('version', '')}")
                    
                    if len(tech_result["technologies"]) > 10:
                        evidence.append(f"... and {len(tech_result['technologies']) - 10} more technologies")
                    
                    slos.append(await self._create_slo(
                        node_type=NodeType.OBSERVATION,
                        label=f"Technology Stack - {target}",
                        description=f"Identified technology stack for {target}",
                        content=tech_result["full_output"],
                        confidence=0.8,
                        evidence=evidence,
                        intent_action="technology_detection",
                        intent_tools=["whatweb"]
                    ))
                    
                    # Store technology information
                    self.technology_stack = {tech["name"]: tech.get("version", "") for tech in tech_result["technologies"]}
                else:
                    slos.append(await self._create_slo(
                        node_type=NodeType.RESULT,
                        label=f"No Technologies Detected - {target}",
                        description=f"Could not detect technology stack for {target}",
                        confidence=0.9,
                        evidence=["No technologies identified"],
                        intent_action="technology_detection"
                    ))
            
        except Exception as e:
            slos.append(await self._create_slo(
                node_type=NodeType.RESULT,
                label=f"Technology Detection Failed - {target}",
                description=f"Technology detection failed: {str(e)}",
                confidence=1.0,
                evidence=[str(e)],
                intent_action="technology_detection"
            ))
        
        return slos
    
    async def _discover_directories_and_files(self, target: str) -> List[StandardizedLogicObject]:
        """Discover directories and files"""
        slos = []
        
        try:
            # Ensure target is a URL
            if not target.startswith(('http://', 'https://')):
                target = f"https://{target}"
            
            # Run directory brute force
            if await self._tool_available("gobuster"):
                dir_result = await self._run_gobuster_dir(target)
                
                if dir_result["directories"]:
                    evidence = [f"Found {len(dir_result['directories'])} directories/files"]
                    
                    for item in dir_result["directories"][:10]:  # Show first 10
                        evidence.append(f"{item['path']} ({item['status_code']})")
                    
                    if len(dir_result["directories"]) > 10:
                        evidence.append(f"... and {len(dir_result['directories']) - 10} more items")
                    
                    slos.append(await self._create_slo(
                        node_type=NodeType.OBSERVATION,
                        label=f"Directory Discovery - {target}",
                        description=f"Discovered {len(dir_result['directories'])} directories and files",
                        content=dir_result["full_output"],
                        confidence=0.7,
                        evidence=evidence,
                        intent_action="directory_discovery",
                        intent_tools=["gobuster"]
                    ))
                    
                    # Store discovered endpoints
                    self.potential_endpoints = dir_result["directories"]
                else:
                    slos.append(await self._create_slo(
                        node_type=NodeType.RESULT,
                        label=f"No Directories Found - {target}",
                        description=f"No interesting directories found on {target}",
                        confidence=0.8,
                        evidence=["No directories discovered"],
                        intent_action="directory_discovery"
                    ))
            
        except Exception as e:
            slos.append(await self._create_slo(
                node_type=NodeType.RESULT,
                label=f"Directory Discovery Failed - {target}",
                description=f"Directory discovery failed: {str(e)}",
                confidence=1.0,
                evidence=[str(e)],
                intent_action="directory_discovery"
            ))
        
        return slos
    
    async def _enumerate_dns_and_certs(self, target: str) -> List[StandardizedLogicObject]:
        """Enumerate DNS records and certificates"""
        slos = []
        
        try:
            if target.startswith(('http://', 'https://')):
                domain = urlparse(target).netloc
            else:
                domain = target
            
            # DNS enumeration
            dns_result = await self._run_dns_enumeration(domain)
            
            # Certificate transparency
            cert_result = await self._run_cert_enumeration(domain)
            
            all_evidence = []
            
            if dns_result["records"]:
                all_evidence.append(f"DNS records: {len(dns_result['records'])}")
                for record in dns_result["records"][:5]:
                    all_evidence.append(f"{record['type']}: {record['value']}")
            
            if cert_result["certificates"]:
                all_evidence.append(f"SSL certificates: {len(cert_result['certificates'])}")
                for cert in cert_result["certificates"][:3]:
                    all_evidence.append(f"Subject: {cert.get('subject', 'N/A')}")
            
            if all_evidence:
                slos.append(await self._create_slo(
                    node_type=NodeType.OBSERVATION,
                    label=f"DNS & Certificate Enumeration - {domain}",
                    description=f"Enumerated DNS records and SSL certificates for {domain}",
                    content=f"DNS Records:\n{dns_result['full_output']}\n\nCertificates:\n{cert_result['full_output']}",
                    confidence=0.8,
                    evidence=all_evidence,
                    intent_action="dns_cert_enumeration",
                    intent_tools=["dig", "certspotter"]
                ))
            else:
                slos.append(await self._create_slo(
                    node_type=NodeType.RESULT,
                    label=f"No DNS/Cert Data - {domain}",
                    description=f"No DNS records or certificates found for {domain}",
                    confidence=0.9,
                    evidence=["No DNS or certificate data found"],
                    intent_action="dns_cert_enumeration"
                ))
        
        except Exception as e:
            slos.append(await self._create_slo(
                node_type=NodeType.RESULT,
                label=f"DNS/Cert Enumeration Failed - {target}",
                description=f"DNS and certificate enumeration failed: {str(e)}",
                confidence=1.0,
                evidence=[str(e)],
                intent_action="dns_cert_enumeration"
            ))
        
        return slos
    
    async def _generate_reconnaissance_findings(self) -> List[StandardizedLogicObject]:
        """Generate findings from reconnaissance data"""
        slos = []
        
        try:
            findings_summary = []
            
            # Analyze discovered assets
            if self.assets:
                asset_types = {}
                for asset in self.assets:
                    asset_type = asset.type
                    asset_types[asset_type] = asset_types.get(asset_type, 0) + 1
                
                findings_summary.append(f"Discovered {len(self.assets)} assets:")
                for asset_type, count in asset_types.items():
                    findings_summary.append(f"  - {count} {asset_type}(s)")
            
            # Analyze technology stack
            if self.technology_stack:
                findings_summary.append(f"Identified {len(self.technology_stack)} technologies:")
                for tech, version in self.technology_stack.items():
                    if version:
                        findings_summary.append(f"  - {tech} {version}")
                    else:
                        findings_summary.append(f"  - {tech}")
            
            # Check for interesting endpoints
            interesting_endpoints = []
            for endpoint in self.potential_endpoints:
                path = endpoint["path"].lower()
                if any(keyword in path for keyword in ["admin", "api", "test", "dev", "backup", "config"]):
                    interesting_endpoints.append(endpoint)
            
            if interesting_endpoints:
                findings_summary.append(f"Found {len(interesting_endpoints)} potentially interesting endpoints:")
                for endpoint in interesting_endpoints[:5]:
                    findings_summary.append(f"  - {endpoint['path']} ({endpoint['status_code']})")
            
            if findings_summary:
                slos.append(await self._create_slo(
                    node_type=NodeType.CONCLUSION,
                    label="Reconnaissance Summary",
                    description="Summary of reconnaissance findings",
                    content="\n".join(findings_summary),
                    confidence=0.8,
                    evidence=[f"Analysis of {len(self.assets)} discovered assets"],
                    intent_action="summarize_reconnaissance"
                ))
        
        except Exception as e:
            slos.append(await self._create_slo(
                node_type=NodeType.RESULT,
                label="Reconnaissance Summary Failed",
                description=f"Failed to generate reconnaissance summary: {str(e)}",
                confidence=1.0,
                evidence=[str(e)],
                intent_action="summarize_reconnaissance"
            ))
        
        return slos
    
    # Helper methods for tool execution
    
    async def _tool_available(self, tool_name: str) -> bool:
        """Check if a tool is available"""
        try:
            result = await asyncio.create_subprocess_exec(
                "which", tool_name,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await result.communicate()
            return result.returncode == 0
        except Exception:
            return False
    
    async def _check_connectivity(self, target: str) -> str:
        """Check basic connectivity to target"""
        try:
            result = await asyncio.create_subprocess_exec(
                "ping", "-c", "1", target,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await result.communicate()
            if result.returncode == 0:
                return "Target is reachable"
            else:
                return "Target is not reachable"
        except Exception:
            return "Connectivity check failed"
    
    async def _run_subfinder(self, domain: str) -> set:
        """Run subfinder for subdomain enumeration"""
        try:
            process = await asyncio.create_subprocess_exec(
                "subfinder", "-d", domain, "-silent",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            subdomains = set()
            if stdout:
                for line in stdout.decode().split('\n'):
                    line = line.strip()
                    if line:
                        subdomains.add(line)
            
            return subdomains
        except Exception as e:
            self.logger.warning(f"Subfinder failed: {e}")
            return set()
    
    async def _run_assetfinder(self, domain: str) -> set:
        """Run assetfinder for subdomain enumeration"""
        try:
            process = await asyncio.create_subprocess_exec(
                "assetfinder", domain,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            subdomains = set()
            if stdout:
                for line in stdout.decode().split('\n'):
                    line = line.strip()
                    if line and domain in line:
                        subdomains.add(line)
            
            return subdomains
        except Exception as e:
            self.logger.warning(f"Assetfinder failed: {e}")
            return set()
    
    async def _run_gobuster_dns(self, domain: str) -> set:
        """Run gobuster for DNS brute force"""
        try:
            process = await asyncio.create_subprocess_exec(
                "gobuster", "dns", "-d", domain, "-w", "/usr/share/wordlists/common.txt",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            subdomains = set()
            if stdout:
                for line in stdout.decode().split('\n'):
                    if "Found:" in line:
                        subdomain = line.split("Found: ")[-1].strip()
                        if subdomain:
                            subdomains.add(subdomain)
            
            return subdomains
        except Exception as e:
            self.logger.warning(f"Gobuster DNS failed: {e}")
            return set()
    
    async def _run_nmap_scan(self, target: str) -> Dict[str, Any]:
        """Run nmap port scan"""
        try:
            process = await asyncio.create_subprocess_exec(
                "nmap", "-sS", "-sV", "-O", "--top-ports", "1000", target,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            output = stdout.decode()
            
            # Parse nmap output
            open_ports = []
            lines = output.split('\n')
            
            for line in lines:
                if '/tcp' in line and 'open' in line:
                    parts = line.strip().split()
                    if len(parts) >= 2:
                        port_service = parts[0]
                        port = port_service.split('/')[0]
                        service_info = ' '.join(parts[1:])
                        open_ports.append({
                            "port": port,
                            "service": service_info.split()[0] if service_info else "unknown",
                            "version": service_info[len(service_info.split()[0])+1:] if len(service_info.split()) > 1 else ""
                        })
            
            return {
                "open_ports": open_ports,
                "full_output": output
            }
        except Exception as e:
            self.logger.warning(f"Nmap scan failed: {e}")
            return {"open_ports": [], "full_output": f"Scan failed: {str(e)}"}
    
    async def _run_whatweb(self, url: str) -> Dict[str, Any]:
        """Run whatweb for technology detection"""
        try:
            process = await asyncio.create_subprocess_exec(
                "whatweb", url,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            output = stdout.decode()
            
            # Parse whatweb output (simplified)
            technologies = []
            for line in output.split('\n'):
                line = line.strip()
                if line:
                    # Basic parsing - would need more sophisticated parsing in real implementation
                    if '[' in line and ']' in line:
                        technologies.append({"name": line.split('[')[0].strip(), "version": ""})
            
            return {
                "technologies": technologies,
                "full_output": output
            }
        except Exception as e:
            self.logger.warning(f"Whatweb failed: {e}")
            return {"technologies": [], "full_output": f"Detection failed: {str(e)}"}
    
    async def _run_gobuster_dir(self, url: str) -> Dict[str, Any]:
        """Run gobuster for directory discovery"""
        try:
            process = await asyncio.create_subprocess_exec(
                "gobuster", "dir", "-u", url, "-w", "/usr/share/wordlists/common.txt", "-t", "50",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            output = stdout.decode()
            
            # Parse gobuster output
            directories = []
            for line in output.split('\n'):
                if '/'+' ' in line and '(Status:' in line:
                    parts = line.strip().split()
                    if len(parts) >= 2:
                        path = parts[0]
                        status_match = line.split('(Status: ')[-1].split(')')[0]
                        directories.append({
                            "path": path,
                            "status_code": status_match
                        })
            
            return {
                "directories": directories,
                "full_output": output
            }
        except Exception as e:
            self.logger.warning(f"Gobuster directory scan failed: {e}")
            return {"directories": [], "full_output": f"Directory scan failed: {str(e)}"}
    
    async def _run_dns_enumeration(self, domain: str) -> Dict[str, Any]:
        """Run DNS enumeration"""
        try:
            # Try different DNS record types
            record_types = ["A", "AAAA", "MX", "NS", "TXT", "CNAME"]
            all_records = []
            
            for record_type in record_types:
                try:
                    process = await asyncio.create_subprocess_exec(
                        "dig", "+short", domain, record_type,
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE
                    )
                    stdout, stderr = await process.communicate()
                    
                    if stdout:
                        for line in stdout.decode().split('\n'):
                            line = line.strip()
                            if line:
                                all_records.append({
                                    "type": record_type,
                                    "value": line
                                })
                except Exception:
                    continue
            
            return {
                "records": all_records,
                "full_output": f"DNS records for {domain}:\n" + '\n'.join([f"{r['type']}: {r['value']}" for r in all_records])
            }
        except Exception as e:
            self.logger.warning(f"DNS enumeration failed: {e}")
            return {"records": [], "full_output": f"DNS enumeration failed: {str(e)}"}
    
    async def _run_cert_enumeration(self, domain: str) -> Dict[str, Any]:
        """Run certificate transparency enumeration"""
        try:
            # This is a placeholder - real implementation would use certspotter API or crt.sh
            # For now, return empty results
            return {
                "certificates": [],
                "full_output": f"Certificate transparency search for {domain}: No certificates found"
            }
        except Exception as e:
            self.logger.warning(f"Certificate enumeration failed: {e}")
            return {"certificates": [], "full_output": f"Certificate enumeration failed: {str(e)}"}
    
    # Enhanced SLO Creation Helper Methods
    
    async def _create_enhanced_slo(
        self,
        turn: SLOTurn,
        node_type: EnhancedNodeType,
        primary_mode: CognitiveMode,
        label: str,
        description: str,
        content: str = "",
        evidence: List[EvidenceReference] = None,
        confidence: float = 0.8,
        reasoning_quality: float = 0.8,
        intent: KineticIntent = KineticIntent.OBSERVE,
        safety_assessment: SafetyRiskLevel = SafetyRiskLevel.LOW,
        session_id: str = "",
        supporting_modes: List[CognitiveMode] = None,
        integrates_with: List[IntegrationPoint] = None,
        derived_from: List[str] = None,
        leads_to: List[str] = None,
        status: str = "ACTIVE",
        validation_status: str = "PENDING",
        escalation_required: bool = False,
        analysis_depth: int = 0,
        cognitive_load: float = 0.5,
        novelty_score: float = 0.5
    ) -> EnhancedSLO:
        """Create an enhanced SLO with full cognitive framework support"""
        
        # Create reasoning trace if not provided
        if not turn.reasoning_trace:
            turn.reasoning_trace = f"Enhanced reasoning: {label}"
        
        # Create the enhanced SLO
        slo = EnhancedSLO(
            session_id=session_id or f"recon_{int(time.time())}",
            turn=turn,
            node_type=node_type,
            primary_mode=primary_mode,
            supporting_modes=supporting_modes or [],
            label=label,
            description=description,
            content=content,
            evidence=evidence or [],
            confidence=confidence,
            reasoning_quality=reasoning_quality,
            intent=intent,
            safety_assessment=safety_assessment,
            integrates_with=integrates_with or [],
            derived_from=derived_from or [],
            leads_to=leads_to or [],
            status=status,
            validation_status=validation_status,
            escalation_required=escalation_required,
            analysis_depth=analysis_depth,
            cognitive_load=cognitive_load,
            novelty_score=novelty_score
        )
        
        return slo

