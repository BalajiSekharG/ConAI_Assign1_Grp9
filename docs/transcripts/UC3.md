# UC3 - Troubleshoot a problem with the sample guide (cited) and escalate if unresolved

**Goal:** Android user reports a camera problem; assistant retrieves the matching guide entry and cites it. Later a microphone problem is not fixed by the guide, so a mock support ticket is raised.

**Success criteria:** TG-03 cited and camera ticked after 'yes'; TG-06 cited for mic; after 'no' a SUP- ticket is created.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** Code TH-4821, I have an Android phone  
<sub>intent=`provide_info` conf=0.802 entities=`{'visit_code': 'TH-4821', 'device_type': 'android'}` actions=`['visit_validated']`</sub>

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

**User:** my camera is not working  
<sub>intent=`report_problem` conf=1.0 entities=`{'steps': ['camera']}` actions=`['retrieved_TG-03']`</sub>

**Assistant:**  
Let's try this - Camera permission denied on Android:  
1. Open Settings > Apps > CareConnect > Permissions > Camera and allow it.  
2. Close other camera apps.  
3. Restart the CareConnect app.  
Source: Troubleshooting Guide [TG-03] "Camera permission denied on Android".  
Did that fix it? (yes/no)

**User:** yes that fixed it  
<sub>intent=`affirm` conf=0.991 actions=`['issue_resolved']`</sub>

**Assistant:**  
Great, glad that fixed it! Marked 'Allow camera access' as done.  
  
Next step (2/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

**User:** now the microphone is not detected  
<sub>intent=`report_problem` conf=1.0 entities=`{'steps': ['microphone']}` actions=`['retrieved_TG-06']`</sub>

**Assistant:**  
Let's try this - Microphone not working on Android:  
1. Open Settings > Apps > CareConnect > Permissions > Microphone and allow it.  
2. Disconnect Bluetooth devices you are not using.  
3. Restart the app.  
Source: Troubleshooting Guide [TG-06] "Microphone not working on Android".  
Did that fix it? (yes/no)

**User:** no  
<sub>intent=`deny` conf=1.0 actions=`['escalated']`</sub>

**Assistant:**  
Sorry, the guide steps didn't solve it. I've flagged this for the (simulated) support team - ticket SUP-7D3AB9. They will contact you before the visit. You can keep going with the other setup steps meanwhile.  
  
Next step (2/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

**User:** what is left?  
<sub>intent=`ask_progress` conf=0.918</sub>

**Assistant:**  
Setup checklist for Android phone / tablet (Android app) (2/7 required done):  
[x] Confirm your visit code  
[ ] Check your internet connection  
[ ] Install the app or open a supported browser  
[x] Allow camera access  
[ ] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next: Check your internet connection. Say 'next step' for instructions.

---

**Result:** PASS  
Final completed steps: ['visit_code', 'camera']  
Outcome: None  
Corrections: []  
Escalations: [{'ticket': 'SUP-7D3AB9', 'issue': 'now the microphone is not detected', 'tried': ['TG-06'], 'device': 'android', 'visit_code': 'TH-4821'}]
