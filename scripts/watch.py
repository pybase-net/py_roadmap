#!/usr/bin/env python3
"""
File watcher for Flask development server.
Watches for changes in Python, HTML, CSS, and JS files and restarts the server.
"""

import subprocess
import sys
import time
import os
import signal
from pathlib import Path

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
except ImportError:
    print("Error: watchdog is not installed. Please run 'make dev-deps' first.")
    sys.exit(1)


class ServerRestartHandler(FileSystemEventHandler):
    """Handler for file system events that restarts the Flask server."""
    
    def __init__(self):
        self.process = None
        self.restart_count = 0
        self.start_server()
    
    def on_modified(self, event):
        """Handle file modification events."""
        if event.is_directory:
            return
        
        # Only restart for specific file types
        if event.src_path.endswith(('.py', '.html', '.css', '.js')):
            print(f"📝 File changed: {event.src_path}")
            self.restart_server()
    
    def start_server(self):
        """Start the Flask development server."""
        env = os.environ.copy()
        env['FLASK_APP'] = 'run.py'
        env['FLASK_ENV'] = 'development'
        
        try:
            self.process = subprocess.Popen(
                [sys.executable, 'run.py'], 
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True
            )
            print(f"🚀 Server started (PID: {self.process.pid})")
            
            # Start a thread to read output
            import threading
            threading.Thread(target=self._read_output, daemon=True).start()
            
        except Exception as e:
            print(f"❌ Error starting server: {e}")
    
    def _read_output(self):
        """Read and display server output."""
        if self.process and self.process.stdout:
            for line in iter(self.process.stdout.readline, ''):
                if line:
                    print(line.rstrip())
    
    def restart_server(self):
        """Restart the Flask server."""
        if self.process:
            print("🔄 Restarting server...")
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        
        self.restart_count += 1
        print(f"🔄 Restart #{self.restart_count}")
        self.start_server()
    
    def stop_server(self):
        """Stop the Flask server."""
        if self.process:
            print("🛑 Stopping server...")
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
            print("✅ Server stopped")


def main():
    """Main function to start the file watcher."""
    print("🔍 Starting Flask development server with file watching...")
    print("📁 Watching for changes in: .py, .html, .css, .js files")
    print("⚡ Server will auto-restart on file changes")
    print("🛑 Press Ctrl+C to stop")
    print("-" * 50)
    
    # Create event handler and observer
    event_handler = ServerRestartHandler()
    observer = Observer()
    
    # Watch the current directory and subdirectories
    watch_paths = [
        '.',
        'app',
        'config',
        'templates',
        'static'
    ]
    
    for path in watch_paths:
        if os.path.exists(path):
            observer.schedule(event_handler, path, recursive=True)
            print(f"👀 Watching: {path}")
    
    observer.start()
    
    def signal_handler(signum, frame):
        """Handle interrupt signals."""
        print("\n🛑 Received interrupt signal")
        observer.stop()
        event_handler.stop_server()
        sys.exit(0)
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping file watcher...")
        observer.stop()
        event_handler.stop_server()
    
    observer.join()


if __name__ == '__main__':
    main()