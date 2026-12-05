# UC5 - Join the simulated visit (blocked until ready, then waiting room)

**Goal:** User tries to join too early in the checklist and is blocked with the missing steps; after completing them, pre-flight checks pass and the user is placed in the simulated waiting room.

**Success criteria:** First join blocked (missing steps listed); after completion, outcome = waiting_room with simulated link.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** TH-4821, laptop, using Chrome  
<sub>intent=`provide_info` conf=0.674 entities=`{'visit_code': 'TH-4821', 'device_type': 'desktop', 'browser': 'chrome'}` actions=`['visit_validated']`</sub>

**Assistant:**  
Found your visit TH-4821: General Medicine with Dr. Asha Rao (synthetic) at 2026-12-02 10:10.  
  
Great - device set to: Laptop / desktop (web browser).  
  
Chrome is a supported browser - marked 'open a supported browser' as done.  
  
Setup checklist for Laptop / desktop (web browser) (2/7 required done):  
[x] Confirm your visit code  
[ ] Check your internet connection  
[x] Install the app or open a supported browser  
[ ] Allow camera access  
[ ] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next step (2/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

**User:** join my visit  
<sub>intent=`join_visit` conf=0.977 actions=`['join_blocked']`</sub>

**Assistant:**  
You can't join yet - these required steps are still open: check your internet connection, allow camera access, allow microphone access, run the audio/video test and accept the telehealth consent form.  
  
Next step (2/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

**User:** speed test 15 mbps  
<sub>intent=`report_step_done` conf=0.693 entities=`{'speed_mbps': 15.0, 'steps': ['network']}` actions=`['network_ok']`</sub>

**Assistant:**  
15 Mbps meets the 1.5 Mbps minimum - internet check done.  
  
Next step (3/7 required done): Allow camera access.  
When the browser asks, click 'Allow' for the camera. If you blocked it earlier, click the camera icon in the address bar and choose 'Always allow'.

**User:** the audio and video test worked  
<sub>intent=`report_step_done` conf=0.999 entities=`{'steps': ['av_test']}` actions=`['steps_marked']`</sub>

**Assistant:**  
Marked as done: Run the audio/video test, Allow camera access and Allow microphone access. (A working audio/video test also confirms camera and microphone access.)  
  
Next step (6/7 required done): Accept the telehealth consent form.  
Read the (sample) telehealth consent form shown before the visit and tick 'I agree'. This is a simulated form; no real data is collected.

**User:** I accepted the consent form  
<sub>intent=`report_step_done` conf=0.997 entities=`{'steps': ['consent']}` actions=`['steps_marked']`</sub>

**Assistant:**  
Marked as done: Accept the telehealth consent form.  
  
All 7 required steps are done - you're ready to join.  
(Optional tip: Sit in a quiet, private room with light in front of you (not behind). Headphones help with privacy and echo.)  
Shall I connect you to the visit now? (yes/no)

**User:** yes  
<sub>intent=`join_visit` conf=1.0 actions=`['join_waiting_room']`</sub>

**Assistant:**  
Pre-flight check passed (network, compatibility, camera, microphone).  
You are in the (simulated) waiting room for your General Medicine visit with Dr. Asha Rao (synthetic), starting at 10:10 (in about 10 min).  
Waiting-room link (simulated): https://telehealth.example.invalid/visit/TH-4821?t=9cd195a02e1f  
You are number 1 in the queue. Keep this window open; the provider will admit you.

---

**Result:** PASS  
Final completed steps: ['visit_code', 'app', 'network', 'av_test', 'camera', 'microphone', 'consent']  
Outcome: {'status': 'waiting_room', 'waiting_room_url': 'https://telehealth.example.invalid/visit/TH-4821?t=9cd195a02e1f', 'queue_position': 1, 'visit_code': 'TH-4821'}  
Corrections: []  
Escalations: []
