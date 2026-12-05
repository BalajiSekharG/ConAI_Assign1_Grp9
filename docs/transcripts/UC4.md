# UC4 - Apply user corrections (device and visit code)

**Goal:** User corrects the device after finishing device-specific steps and then corrects the visit code; assistant updates state, resets only the device-specific steps and re-validates the new code.

**Success criteria:** Device android->ios (app/camera reset, network kept); code TH-4821->TH-7742 re-validated; 2 corrections logged.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** TH-4821 on Android  
<sub>intent=`provide_info` conf=0.393 entities=`{'visit_code': 'TH-4821', 'device_type': 'android'}` actions=`['visit_validated']`</sub>

**Assistant:**  
Found your visit TH-4821: General Medicine with Dr. Asha Rao (synthetic) at 2026-12-02 10:10.  
  
Great - device set to: Android phone / tablet (Android app).  
  
Setup checklist for Android phone / tablet (Android app) (1/7 required done):  
[x] Confirm your visit code  
[ ] Check your internet connection  
[ ] Install the app or open a supported browser  
[ ] Allow camera access  
[ ] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next step (1/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

**User:** speed is 30 mbps  
<sub>intent=`report_problem` conf=0.501 entities=`{'speed_mbps': 30.0, 'steps': ['network']}` actions=`['network_ok']`</sub>

**Assistant:**  
30 Mbps meets the 1.5 Mbps minimum - internet check done.  
  
Next step (2/7 required done): Install the app or open a supported browser.  
Install 'CareConnect Telehealth' from Google Play (requires Android 10 or later) and sign in with the visit code.

**User:** I installed the app and allowed the camera  
<sub>intent=`report_step_done` conf=0.999 entities=`{'steps': ['app', 'camera']}` actions=`['steps_marked']`</sub>

**Assistant:**  
Marked as done: Install the app or open a supported browser and Allow camera access.  
  
Next step (4/7 required done): Allow microphone access.  
Open Settings > Apps > CareConnect > Permissions > Microphone and choose 'Allow only while using the app'.

**User:** Actually I'm on an iPhone, not Android  
<sub>intent=`correction` conf=1.0 entities=`{'device_type': 'ios', 'negated_device_types': ['android']}` actions=`['correct_device_type']`</sub>

**Assistant:**  
Got it - switched your device from Android phone / tablet (Android app) to iPhone / iPad (iOS app). I've reset install the app or open a supported browser and allow camera access because they have to be done again on the new device; your other progress is kept.  
  
Next step (2/7 required done): Install the app or open a supported browser.  
Install 'CareConnect Telehealth' from the App Store (requires iOS 15 or later) and sign in with the visit code.

**User:** sorry, my code is actually TH-7742  
<sub>intent=`correction` conf=1.0 entities=`{'visit_code': 'TH-7742'}` actions=`['correct_visit_code', 'visit_validated']`</sub>

**Assistant:**  
Updated your visit code from TH-4821 to TH-7742. Found your visit TH-7742: Physiotherapy with Mr. Leo Tan (synthetic) at 2026-12-02 10:05.  
  
Next step (2/7 required done): Install the app or open a supported browser.  
Install 'CareConnect Telehealth' from the App Store (requires iOS 15 or later) and sign in with the visit code.

**User:** what is left?  
<sub>intent=`ask_progress` conf=0.918</sub>

**Assistant:**  
Setup checklist for iPhone / iPad (iOS app) (2/7 required done):  
[x] Confirm your visit code  
[x] Check your internet connection  
[ ] Install the app or open a supported browser  
[ ] Allow camera access  
[ ] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next: Install the app or open a supported browser. Say 'next step' for instructions.

---

**Result:** PASS  
Final completed steps: ['visit_code', 'network']  
Outcome: None  
Corrections: [{'turn': 4, 'slot': 'device_type', 'old': 'android', 'new': 'ios'}, {'turn': 5, 'slot': 'visit_code', 'old': 'TH-4821', 'new': 'TH-7742'}]  
Escalations: []
