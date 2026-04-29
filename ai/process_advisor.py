from ai.claude_client import ClaudeClient
from ai.prompts import PROCESS_ANALYSIS_TEMPLATE
from core.process_analyzer import ProcessAnalyzer

class ProcessAdvisor:
    def __init__(self, claude: ClaudeClient):
        self.claude = claude
        self.analyzer = ProcessAnalyzer()

    def analyze_top_processes(self, processes: list[dict], total_ram_gb: float, used_percent: float) -> str:
        table = self.analyzer.format_process_table(processes, top_n=15)
        prompt = PROCESS_ANALYSIS_TEMPLATE.format(
            total_ram_gb=total_ram_gb,
            used_percent=used_percent,
            process_table=table,
        )
        return self.claude.analyze(prompt)
