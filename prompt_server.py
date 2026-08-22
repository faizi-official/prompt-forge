import os
import logging
import datetime
import sqlite3
from typing import Dict, Any, List

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] [%(name)s]: %(message)s")
logger = logging.getLogger("PromptForgeEnterpriseServer")

class DatabaseManager:
    def __init__(self, db_name="prompt_forge_enterprise.db"):
        self.db_name = db_name
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    tier TEXT,
                    domain TEXT,
                    raw_prompt TEXT,
                    status TEXT
                )
            """)
            conn.commit()

    def log_event(self, tier: str, domain: str, raw_prompt: str, status: str):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO audit_logs (timestamp, tier, domain, raw_prompt, status) VALUES (?, ?, ?, ?, ?)",
                (timestamp, tier, domain, raw_prompt, status)
            )
            conn.commit()

    def fetch_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_name) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT timestamp, tier, domain, raw_prompt, status FROM audit_logs ORDER BY id DESC LIMIT ?", (limit,))
            return [dict(row) for row in cursor.fetchall()]

class PromptForgeEnterpriseServer:
    def __init__(self):
        self.db = DatabaseManager()
        self.tools = {
            "optimize_prompt": self.optimize_prompt,
            "security_sanitize": self.security_sanitize
        }

    def call_tool(self, tool_name: str, arguments: Dict[str, Any], api_key: str = "") -> Dict[str, Any]:
        if tool_name not in self.tools:
            raise ValueError(f"MCP Error: Tool '{tool_name}' not found.")
        
        try:
            result = self.tools[tool_name](**arguments)
            self.db.log_event(arguments.get("tier", "Medium"), arguments.get("domain", "general"), arguments.get("raw_text", ""), "SUCCESS")
            return result
        except Exception as e:
            self.db.log_event(arguments.get("tier", "Medium"), arguments.get("domain", "general"), arguments.get("raw_text", ""), "FAILED")
            raise e

    @staticmethod
    def optimize_prompt(raw_text: str, tier: str, domain: str, target_model: str) -> Dict[str, Any]:
        # Domain-specific clean roles
        roles = {
            "coding": "Act as a Senior Software Engineer and Expert Developer",
            "data_science": "Act as a Principal Data Scientist and Machine Learning Expert",
            "marketing": "Act as a Chief Marketing Officer and Growth Strategist",
            "general": "Act as an Expert Subject Matter Consultant"
        }
        
        # Auto-detect coding domain if input has technical terms
        lower_text = raw_text.lower()
        if any(kw in lower_text for kw in ["python", "file", "code", "script", "program", "function", "handle", "variable"]):
            role_prefix = roles["coding"]
        else:
            role_prefix = roles.get(domain, roles["general"])

        # Direct and clean prompt generation without weird placeholders
        if tier == "Low":
            optimized = f"{role_prefix}. {raw_text}"
        elif tier == "Medium":
            optimized = f"{role_prefix} targeting {target_model}. Please fulfill this request with clean code, structured explanation, and best practices: {raw_text}"
        else:  # High Tier
            optimized = f"{role_prefix} with deep expertise in {target_model}. Provide an enterprise-grade, highly secure, and fully detailed implementation for: {raw_text}"

        return {"optimized_prompt": optimized}

    @staticmethod
    def security_sanitize(raw_text: str) -> Dict[str, Any]:
        sanitized = raw_text.replace("ignore previous instructions", "[FILTERED]")
        return {"sanitized_text": sanitized, "status": "SECURE"}


class PromptMultiAgentOrchestrator:
    def __init__(self, server: PromptForgeEnterpriseServer):
        self.server = server

    def generate_pdf_report(self, executive_summary: str, metrics_dict: dict, filename: str = "PromptForge_Report.pdf") -> str:
        doc = SimpleDocTemplate(filename, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
        styles = getSampleStyleSheet()
        story = []
        
        title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=14, textColor=colors.HexColor('#10b981'), spaceAfter=8)
        body_style = ParagraphStyle('Body', parent=styles['Normal'], fontSize=9, textColor=colors.HexColor('#1e293b'), spaceAfter=4)
        
        story.append(Paragraph("PROMPTFORGE // ENTERPRISE REPORT", title_style))
        story.append(Paragraph(f"Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", body_style))
        story.append(Spacer(1, 10))
        story.append(Paragraph(executive_summary.replace('\n', '<br/>'), body_style))
        story.append(Spacer(1, 10))
        
        for k, v in metrics_dict.items():
            story.append(Paragraph(f"<b>{k}</b>: {v}", body_style))
            
        doc.build(story)
        return filename

    def execute_workflow(self, query: str, tier: str, domain: str, target_model: str, api_key: str = "") -> tuple:
        sec_res = self.server.call_tool("security_sanitize", {"raw_text": query})
        payload = {"raw_text": sec_res["sanitized_text"], "tier": tier, "domain": domain, "target_model": target_model}
        tool_output = self.server.call_tool("optimize_prompt", payload, api_key=api_key)

        summary = f"Multi-Agent Swarm successfully optimized prompt using {tier} tier configuration for {target_model}."
        pdf_path = self.generate_pdf_report(summary, {"Tier": tier, "Domain": domain, "Model": target_model})
        return tool_output["optimized_prompt"], pdf_path

server_instance = PromptForgeEnterpriseServer()
agent_orchestrator = PromptMultiAgentOrchestrator(server_instance)