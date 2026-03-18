import time
from rich.console import Console

console = Console()

def run_step(label, func, *args, **kwargs):
    start = time.time()
    console.print(f"[yellow]{label}...[/yellow]")
    
    result = func(*args, **kwargs)
    
    duration = time.time() - start
    console.print(f"[green]✔ Done in {duration:.2f}s[/green]\n")
    
    return result