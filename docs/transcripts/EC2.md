# EC2 - Cancelled and unknown visit codes

**Goal:** Assistant refuses unusable codes and keeps asking.

**Success criteria:** Cancelled, not-found and expired codes rejected; TG-12 suggested after 3 attempts.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** TH-6194  
<sub>intent=`provide_info` conf=0.0 entities=`{'visit_code': 'TH-6194'}` actions=`['visit_cancelled']`</sub>

**Assistant:**  
Visit TH-6194 was cancelled, so it can't be joined. Please contact the clinic to rebook, or send another code.

**User:** TH-9999  
<sub>intent=`provide_info` conf=0.0 entities=`{'visit_code': 'TH-9999'}` actions=`['visit_not_found']`</sub>

**Assistant:**  
I couldn't find a visit with code TH-9999. Please check your confirmation and try again.

**User:** TH-3307  
<sub>intent=`provide_info` conf=0.0 entities=`{'visit_code': 'TH-3307'}` actions=`['visit_expired']`</sub>

**Assistant:**  
The join window for visit TH-3307 (started 2026-12-02 08:00) has closed. Please contact the clinic to rebook.  
  
If your code keeps failing, see Troubleshooting Guide [TG-12] "Visit code or visit link not working" or contact the clinic for a new code.

---

**Result:** PASS  
Final completed steps: []  
Outcome: None  
Corrections: []  
Escalations: []
