import datetime

# In-memory storage instead of SQLite backend
logs_store = []

def init_db():
    # No backend definition required
    pass

def log_activity(app_name, device, pid, status, suspicious=False, duration_secs=0):
    global logs_store
    timestamp = datetime.datetime.now().isoformat()
    logs_store.append({
        "id": len(logs_store) + 1,
        "timestamp": timestamp,
        "app_name": app_name,
        "device": device,
        "pid": pid,
        "status": status,
        "suspicious": 1 if suspicious else 0,
        "duration_secs": duration_secs
    })
    # Keep only the last 2000 logs to prevent memory issues
    if len(logs_store) > 2000:
        logs_store = logs_store[-2000:]

def get_recent_logs(limit=50):
    # Sort by timestamp descending
    sorted_logs = sorted(logs_store, key=lambda x: x["timestamp"], reverse=True)
    return sorted_logs[:limit]

def get_stats():
    cam_count = sum(1 for log in logs_store if log["device"] == "Camera" and log["status"] == "Started")
    mic_count = sum(1 for log in logs_store if log["device"] == "Microphone" and log["status"] == "Started")
    suspicious_count = sum(1 for log in logs_store if log["suspicious"] == 1)

    return {
        "camera_accesses": cam_count,
        "microphone_accesses": mic_count,
        "suspicious_flags": suspicious_count
    }
