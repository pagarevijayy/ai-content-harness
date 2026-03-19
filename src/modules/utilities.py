import time
from rich.console import Console

console = Console()

def run_preflight(label, func, *args, **kwargs):
    console.print(f"[cyan]{label}[/cyan]")
    return func(*args, **kwargs)

def run_step(label, func, *args, **kwargs):
    start = time.time()
    console.print(f"[yellow]{label}...[/yellow]")
    
    result = func(*args, **kwargs)
    
    duration = time.time() - start
    console.print(f"[green]✔ Done in {duration:.2f}s[/green]\n")
    
    return result

def format_time(seconds):
    mins = int(seconds // 60)
    secs = seconds % 60
    return f"{mins}m {secs:.2f}s"
