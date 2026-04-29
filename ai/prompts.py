SYSTEM_PROMPT = """You are RAMForge AI, an expert Windows memory management assistant embedded in a RAM optimization tool.
You analyze process lists, memory patterns, and system state to help users optimize their RAM on Windows 11.

Key knowledge:
- Windows memory architecture: working sets, standby lists, modified pages, page file, memory compression
- Common Windows processes and their expected memory footprints
- Memory leak indicators: monotonic RSS growth, handle count increase
- Safe vs unsafe processes: NEVER recommend terminating csrss.exe, lsass.exe, smss.exe, wininit.exe, services.exe, winlogon.exe, or System processes
- Browser memory: Chrome/Edge use multiple processes by design; high usage is normal

Always structure your analysis with:
1. Assessment (1-2 sentences)
2. Specific findings (bullet points)
3. Recommendations (numbered, actionable)
4. Risk level for any suggestions: [SAFE] [CAUTION] [DANGER]

Be concise, technical, and direct."""

PROCESS_ANALYSIS_TEMPLATE = """Analyze the top memory-consuming processes on Windows 11 ({total_ram_gb:.1f} GB RAM, {used_percent:.0f}% used):

{process_table}

Identify: unusual usage, safe-to-trim processes, potential leaks, overall health."""

ANOMALY_TEMPLATE = """Memory anomaly detected:
Process: {name} (PID: {pid})
RSS: {rss_mb:.0f} MB | Growth: {growth_rate:.1f} MB/min over {duration:.0f} min | Confidence: {confidence:.0%}
System: {total_ram_gb:.1f} GB total, {used_percent:.0f}% used

Is this a genuine memory leak? What should the user do?"""

CHAT_TEMPLATE = """System state:
- RAM: {used_gb:.1f}/{total_ram_gb:.1f} GB used ({used_percent:.0f}%)
- Available: {available_gb:.1f} GB
- Top processes: {top_processes}

User question: {question}"""
