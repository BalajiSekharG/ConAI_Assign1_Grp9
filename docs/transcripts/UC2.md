# UC2 - Track completed setup steps across turns

**Goal:** User reports several completed steps in free text over multiple turns; assistant ticks them, reports progress and gives the next pending step.

**Success criteria:** 5/7 required steps ticked from free text; progress listed; next step = audio/video test.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** My visit code is TH-4821 and I'm on my laptop  
<sub>intent=`provide_info` conf=0.999 entities=`{'visit_code': 'TH-4821', 'device_type': 'desktop'}` actions=`['visit_validated']`</sub>

**Assistant:**  
Found your visit TH-4821: General Medicine with Dr. Asha Rao (synthetic) at 2026-12-02 10:10.  
  
Great - device set to: Laptop / desktop (web browser).  
  
Setup checklist for Laptop / desktop (web browser) (1/7 required done):  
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

**User:** my speed test says 20 mbps  
<sub>intent=`report_problem` conf=0.709 entities=`{'speed_mbps': 20.0, 'steps': ['network']}` actions=`['network_ok']`</sub>

**Assistant:**  
20 Mbps meets the 1.5 Mbps minimum - internet check done.  
  
Next step (2/7 required done): Install the app or open a supported browser.  
Use a supported browser: Chrome 110+, Edge 110+, Firefox 115+ or Safari 16+. Internet Explorer is not supported. No installation is needed.

**User:** I opened Chrome and allowed the camera and the mic  
<sub>intent=`report_step_done` conf=1.0 entities=`{'device_type': 'desktop', 'browser': 'chrome', 'steps': ['app', 'camera', 'microphone']}` actions=`['steps_marked']`</sub>

**Assistant:**  
Chrome is a supported browser - marked 'open a supported browser' as done.  
  
Marked as done: Allow camera access and Allow microphone access.  
  
Next step (5/7 required done): Run the audio/video test.  
Open the 'Test my device' page from the visit link. You should see yourself and the sound bar should move when you speak.

**User:** what is left?  
<sub>intent=`ask_progress` conf=0.918</sub>

**Assistant:**  
Setup checklist for Laptop / desktop (web browser) (5/7 required done):  
[x] Confirm your visit code  
[x] Check your internet connection  
[x] Install the app or open a supported browser  
[x] Allow camera access  
[x] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next: Run the audio/video test. Say 'next step' for instructions.

**User:** next step  
<sub>intent=`ask_next_step` conf=0.967</sub>

**Assistant:**  
Next step (5/7 required done): Run the audio/video test.  
Open the 'Test my device' page from the visit link. You should see yourself and the sound bar should move when you speak.

---

**Result:** PASS  
Final completed steps: ['visit_code', 'network', 'app', 'camera', 'microphone']  
Outcome: None  
Corrections: []  
Escalations: []
