def main() -> None:
    from .main import main as repl_main
    repl_main()

def tui() -> None:
    from .tui import run_tui
    run_tui()
