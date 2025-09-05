import re
from datetime import datetime
from typing import List, Dict, Optional
 
class LogParser:
    def __init__(self, log_file_path: str):
        """Initialize the parser with a log file path."""
        self.log_file_path = log_file_path
        self.log_entries = []
        self.parse_logs()
   
    def parse_logs(self):
        """Parse the log file and extract structured data."""
        with open(self.log_file_path, 'r', encoding='utf-8') as file:
            content = file.read()
       
        # Split by timestamp pattern
        timestamp_pattern = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}):'
        entries = re.split(timestamp_pattern, content)
       
        # Process entries (skip first empty element)
        for i in range(1, len(entries), 2):
            if i + 1 < len(entries):
                timestamp_str = entries[i]
                entry_content = entries[i + 1].strip()
               
                # Parse the entry content
                entry_data = self._parse_entry_content(timestamp_str, entry_content)
                if entry_data:
                    self.log_entries.append(entry_data)
   
    def _parse_entry_content(self, timestamp_str: str, content: str) -> Optional[Dict]:
        """Parse individual log entry content."""
        try:
            timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
           
            # Extract key-value pairs
            data = {'timestamp': timestamp, 'raw_content': content}
           
            # Parse structured fields
            patterns = {
                'task_name': r'task_name="([^"]*)"',
                'task': r'task="([^"]*)"',
                'agent': r'agent="([^"]*)"',
                'status': r'status="([^"]*)"',
                'output': r'output="([^"]*)"'
            }
           
            for field, pattern in patterns.items():
                match = re.search(pattern, content, re.DOTALL)
                if match:
                    data[field] = match.group(1)
           
            return data
        except ValueError:
            return None
   
    def get_by_timestamp(self, target_timestamp: str) -> Optional[Dict]:
        """Get log entry by exact timestamp string (YYYY-MM-DD HH:MM:SS)."""
        try:
            target_dt = datetime.strptime(target_timestamp, '%Y-%m-%d %H:%M:%S')
            for entry in self.log_entries:
                if entry['timestamp'] == target_dt:
                    return entry
        except ValueError:
            print(f"Invalid timestamp format: {target_timestamp}")
        return None
   
    def get_by_time_range(self, start_time: str, end_time: str) -> List[Dict]:
        """Get log entries within a time range."""
        try:
            start_dt = datetime.strptime(start_time, '%Y-%m-%d %H:%M:%S')
            end_dt = datetime.strptime(end_time, '%Y-%m-%d %H:%M:%S')
           
            return [entry for entry in self.log_entries
                   if start_dt <= entry['timestamp'] <= end_dt]
        except ValueError as e:
            print(f"Invalid timestamp format: {e}")
            return []
   
    def get_by_date(self, date_str: str) -> List[Dict]:
        """Get all log entries for a specific date (YYYY-MM-DD)."""
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            return [entry for entry in self.log_entries
                   if entry['timestamp'].date() == target_date]
        except ValueError:
            print(f"Invalid date format: {date_str}")
            return []
   
    def get_by_status(self, status: str) -> List[Dict]:
        """Get log entries by status (started, completed, etc.)."""
        return [entry for entry in self.log_entries
               if entry.get('status') == status]
   
    def get_by_task_name(self, task_name: str) -> List[Dict]:
        """Get log entries by task name."""
        return [entry for entry in self.log_entries
               if entry.get('task_name') == task_name]
   
    def get_latest_entry(self) -> Optional[Dict]:
        """Get the most recent log entry."""
        if self.log_entries:
            return max(self.log_entries, key=lambda x: x['timestamp'])
        return None
   
    def print_entry(self, entry: Dict):
        """Pretty print a log entry."""
        if not entry:
            print("No entry found")
            return
       
        print(f"Timestamp: {entry['timestamp']}")
        print(f"Task Name: {entry.get('task_name', 'N/A')}")
        print(f"Agent: {entry.get('agent', 'N/A')}")
        print(f"Status: {entry.get('status', 'N/A')}")
       
        if 'task' in entry:
            print(f"Task: {entry['task']}")
       
        if 'output' in entry:
            print(f"Output: {entry['output'][:200]}...")  # Truncate long outputs
       
        print("-" * 50)
 
# Example usage
if __name__ == "__main__":
    # Initialize parser
    parser = LogParser('logs.txt')
   
    # Example 1: Get entry by exact timestamp
    print("=== Entry by exact timestamp ===")
    entry = parser.get_by_timestamp('2025-09-01 11:41:30')
    parser.print_entry(entry)
   
    # Example 2: Get entries in time range
    print("\n=== Entries in time range ===")
    entries = parser.get_by_time_range('2025-09-01 11:41:00', '2025-09-01 11:42:00')
    for entry in entries:
        parser.print_entry(entry)
   
    # Example 3: Get entries by date
    print("\n=== Entries by date ===")
    entries = parser.get_by_date('2025-09-01')
    print(f"Found {len(entries)} entries for 2025-09-01")
   
    # Example 4: Get completed tasks
    print("\n=== Completed tasks ===")
    completed_entries = parser.get_by_status('completed')
    for entry in completed_entries:
        print(f"{entry['timestamp']}: {entry.get('task_name', 'Unknown')} - {entry.get('agent', 'Unknown')}")
   
    # Example 5: Get latest entry
    print("\n=== Latest entry ===")
    latest = parser.get_latest_entry()
    parser.print_entry(latest)