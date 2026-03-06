import time

ALLOWED_APPS = {
    "svchost.exe",
    "teams.exe",
    "zoom.exe",
    "chrome.exe",
    "firefox.exe",
    "msedge.exe",
    "applicationframehost.exe",
    "explorer.exe",
    "discord.exe",
    "windowscamera",
    "soundrecorder",
    "obs64.exe",
    "obs32.exe",
    "whatsapp.exe",
    "skype.exe",
    "webex.exe",
    "slack.exe"
}

activity_tracker = {}

def analyze_activity(app_name, device):
    suspicious = False
    reasons = []

    is_known = False
    app_lower = app_name.lower()
    for allowed in ALLOWED_APPS:
        if allowed in app_lower:
            is_known = True
            break
    
    if not is_known:
        suspicious = True
        reasons.append("Unknown App")

    now = time.time()
    key = f"{app_name}_{device}"

    if key not in activity_tracker:
        activity_tracker[key] = {
            "start_time": now,
            "accesses": [now]
        }
    else:
        tracker = activity_tracker[key]
        
        duration = now - tracker["start_time"]
        if duration > 1800:
            suspicious = True
            reasons.append(f"Long access ({int(duration/60)}m)")

        tracker["accesses"] = [t for t in tracker["accesses"] if now - t <= 60]
        tracker["accesses"].append(now)

        if len(tracker["accesses"]) > 5:
            suspicious = True
            reasons.append("Multiple accesses in short time")

    return suspicious, reasons

def clear_activity(app_name, device):
    key = f"{app_name}_{device}"
    if key in activity_tracker:
        del activity_tracker[key]
