# UC1 - Start setup and collect missing / invalid information

**Goal:** User starts without details; assistant asks for the visit code, rejects an invalid one, validates a correct one, asks for the device and returns a device-specific checklist.

**Success criteria:** Visit TH-4821 validated, device = desktop, checklist shown, next step (internet check) requested.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** Hi, I need to get ready for my video appointment  
<sub>intent=`start_setup` conf=1.0</sub>

**Assistant:**  
Sure, let's get you ready for your video visit.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** TH-48  
<sub>intent=`provide_info` conf=0.0 entities=`{'invalid_visit_code': 'TH-48'}` actions=`['reject_invalid_code']`</sub>

**Assistant:**  
'TH-48' doesn't look like a visit code. Codes are TH followed by 4 digits, e.g. TH-1234.

**User:** 4821  
<sub>intent=`provide_info` conf=0.0 entities=`{'visit_code': 'TH-4821'}` actions=`['visit_validated']`</sub>

**Assistant:**  
Found your visit TH-4821: General Medicine with Dr. Asha Rao (synthetic) at 2026-12-02 10:10.  
  
Which device will you use for the visit? Reply with one of: laptop/desktop (browser), iPhone/iPad, or Android phone/tablet.

**User:** I'll use my laptop with Chrome  
<sub>intent=`provide_info` conf=0.89 entities=`{'device_type': 'desktop', 'browser': 'chrome'}`</sub>

**Assistant:**  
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

---

**Result:** PASS  
Final completed steps: ['visit_code', 'app']  
Outcome: None  
Corrections: []  
Escalations: []
