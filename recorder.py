"""
Recorder module - Handles global mouse click detection and screenshot capture.
"""
import threading
from datetime import datetime
from pynput import mouse
from mss import mss
from PIL import Image
import io


class ClickRecorder:
    def __init__(self):
        self.is_recording = False
        self.clicks = []  # List of (timestamp, x, y, image)
        self.listener = None
        
    def start_recording(self):
        """Start listening for mouse clicks."""
        self.is_recording = True
        self.clicks = []
        
        print("Starting mouse listener...")
        
        # Start mouse listener in a separate thread
        self.listener = mouse.Listener(on_click=self._on_click)
        self.listener.start()
        
        print(f"Mouse listener started. Recording: {self.is_recording}")
        
    def stop_recording(self):
        """Stop listening for mouse clicks."""
        self.is_recording = False
        if self.listener:
            self.listener.stop()
        print("Recording stopped.")
            
    def _on_click(self, x, y, button, pressed):
        """Callback when mouse is clicked."""
        print(f"Click detected: ({x}, {y}), button={button}, pressed={pressed}, recording={self.is_recording}")
        
        # Only capture on button press (not release) and when recording
        if pressed and self.is_recording and button == mouse.Button.left:
            print(f"Capturing screenshot for click at ({x}, {y})...")
            # Small delay to let UI update if needed
            threading.Timer(0.05, lambda: self._capture_screen(x, y)).start()
            
    def _capture_screen(self, x, y):
        """Capture the entire screen."""
        try:
            # Create a new mss instance for this thread (thread-safe)
            with mss() as sct:
                # Capture the primary monitor
                screenshot = sct.grab(sct.monitors[1])
                
                # Convert to PIL Image
                img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
            
            # Store the click data
            timestamp = datetime.now()
            self.clicks.append({
                'timestamp': timestamp,
                'x': x,
                'y': y,
                'image': img
            })
            
            print(f"Captured click at ({x}, {y}) - Total: {len(self.clicks)}")
            
        except Exception as e:
            print(f"Error capturing screen: {e}")
            import traceback
            traceback.print_exc()
            
    def get_clicks(self):
        """Return the list of captured clicks."""
        return self.clicks
    
    def get_click_count(self):
        """Return the number of captured clicks."""
        return len(self.clicks)
