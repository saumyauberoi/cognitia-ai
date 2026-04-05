class XAILogger:
    def __init__(self):
        self.logs = []
        
    def log_decision(self, task_id: str, date: str, heuristics: str, decision_type: str):
        log_entry = {
            "task_id": task_id,
            "date": date,
            "reasoning": f"Scheduled '{task_id}' on {date}. Reason: {heuristics} [{decision_type}]",
            "heuristics": heuristics
        }
        self.logs.append(log_entry)
        return log_entry["reasoning"]

    def get_logs(self):
        return self.logs

    def clear(self):
        self.logs = []

xai_logger = XAILogger()
