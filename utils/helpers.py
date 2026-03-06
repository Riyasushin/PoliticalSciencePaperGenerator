"""Helper utilities."""

import json
import os
from typing import Any, Dict
from datetime import datetime


def load_requirements(file_path: str) -> str:
    """Load requirements from a markdown file."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Requirements file not found: {file_path}")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def save_intermediate_result(data: Dict[str, Any], stage: str, output_dir: str = "output") -> str:
    """Save intermediate result to JSON file."""
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{stage}_{timestamp}.json"
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    return filepath


def format_word_count(count: int) -> str:
    """Format word count with color indicator."""
    if count < 2500:
        return f"[red]{count}[/red] (不足2500字)"
    elif count > 10000:
        return f"[yellow]{count}[/yellow] (超过10000字)"
    else:
        return f"[green]{count}[/green]"
