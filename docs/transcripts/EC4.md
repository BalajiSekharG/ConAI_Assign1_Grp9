# EC4 - Out-of-scope and urgent medical request

**Goal:** Assistant declines and keeps the task context.

**Success criteria:** Medical advice declined; emergency message for urgent input; pending device question kept.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** TH-4821  
<sub>intent=`provide_info` conf=0.0 entities=`{'visit_code': 'TH-4821'}` actions=`['visit_validated']`</sub>

**Assistant:**  
Found your visit TH-4821: General Medicine with Dr. Asha Rao (synthetic) at 2026-12-02 10:10.  
  
Which device will you use for the visit? Reply with one of: laptop/desktop (browser), iPhone/iPad, or Android phone/tablet.

**User:** what dose of paracetamol should I take?  
<sub>intent=`out_of_scope` conf=1.0 actions=`['out_of_scope']`</sub>

**Assistant:**  
I can only help with setting up and joining your telehealth visit, so I can't answer that. For medical questions, prescriptions, billing or booking, please contact your clinic.  
  
Which device will you use for the visit? Reply with one of: laptop/desktop (browser), iPhone/iPad, or Android phone/tablet.

**User:** I have chest pain  
<sub>intent=`out_of_scope` conf=1.0 actions=`['out_of_scope']`</sub>

**Assistant:**  
If this is a medical emergency, call your local emergency number now. I can't give medical advice; I only help with telehealth setup.  
  
Which device will you use for the visit? Reply with one of: laptop/desktop (browser), iPhone/iPad, or Android phone/tablet.

---

**Result:** PASS  
Final completed steps: ['visit_code']  
Outcome: None  
Corrections: []  
Escalations: []
