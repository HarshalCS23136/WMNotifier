import threading
from database import init_db
from monitor import HardwareMonitor
from overlay import IndicatorOverlay
from app import run_server

def main():
    print("Initializing Database...")
    init_db()

    print("Starting Overlay...")
    overlay = IndicatorOverlay()

    def state_update(new_state):
        # Schedule update safely on tkinter main thread
        overlay.root.after(0, overlay.update_state, new_state)

    print("Starting Hardware Monitor...")
    monitor = HardwareMonitor(state_callback=state_update)
    monitor.start()

    print("Starting Flask Dashboard on http://localhost:5000 ...")
    flask_thread = threading.Thread(target=run_server, daemon=True)
    flask_thread.start()

    print("Running GUI Mainloop. Close floating dot app to exit or use Ctrl+C in terminal.")
    try:
        overlay.run()
    except KeyboardInterrupt:
        pass
    finally:
        monitor.stop()

if __name__ == '__main__':
    main()
