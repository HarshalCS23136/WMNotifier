import winreg
import time
import threading
from database import log_activity
from analyzer import analyze_activity, clear_activity

class HardwareMonitor:
    def __init__(self, state_callback):
        self.state_callback = state_callback
        self.running = False
        self.active_camera_apps = set()
        self.active_mic_apps = set()

    def get_active_apps(self, device_type):
        active_apps = []
        base_path = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\{device_type}"
        base_path_sys = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\{device_type}\NonPackaged"
        
        def check_key(path):
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as key:
                    i = 0
                    while True:
                        try:
                            app_name = winreg.EnumKey(key, i)
                            i += 1
                            try:
                                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, rf"{path}\{app_name}") as app_key:
                                    last_used_stop, _ = winreg.QueryValueEx(app_key, "LastUsedTimeStop")
                                    if last_used_stop == 0:
                                        active_apps.append(app_name)
                            except FileNotFoundError:
                                pass
                        except OSError:
                            break
            except FileNotFoundError:
                pass


        check_key(base_path)
        check_key(base_path_sys)

        return set(active_apps)

    def poll(self):
        while self.running:
            try:
                current_cam = self.get_active_apps('webcam')
                current_mic = self.get_active_apps('microphone')

                for app in current_cam - self.active_camera_apps:
                    suspicious, reasons = analyze_activity(app, 'Camera')
                    log_activity(app, 'Camera', 0, 'Started', suspicious=suspicious)
                
                for app in self.active_camera_apps - current_cam:
                    clear_activity(app, 'Camera')
                    log_activity(app, 'Camera', 0, 'Ended')

                for app in current_mic - self.active_mic_apps:
                    suspicious, reasons = analyze_activity(app, 'Microphone')
                    log_activity(app, 'Microphone', 0, 'Started', suspicious=suspicious)
                
                for app in self.active_mic_apps - current_mic:
                    clear_activity(app, 'Microphone')
                    log_activity(app, 'Microphone', 0, 'Ended')

                self.active_camera_apps = current_cam
                self.active_mic_apps = current_mic

                self.state_callback({
                    'camera': len(current_cam) > 0,
                    'microphone': len(current_mic) > 0
                })

            except Exception as e:
                print(f"Monitor error: {e}")

            time.sleep(2)

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self.poll, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
