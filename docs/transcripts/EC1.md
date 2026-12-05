# EC1 - Empty and gibberish input

**Goal:** Assistant re-prompts and then offers a menu.

**Success criteria:** No crash; re-prompt for visit code; menu offered after 2 unknown turns.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** (empty)  
<sub>intent=`empty` conf=0.0</sub>

**Assistant:**  
I didn't receive any text. What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** asdf qwer  
<sub>intent=`unknown` conf=0.0</sub>

**Assistant:**  
Sorry, I didn't understand that. What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** zzzz  
<sub>intent=`unknown` conf=0.0</sub>

**Assistant:**  
I'm still not sure what you mean. You can say: 'next step', 'what is left?', 'my camera is not working', 'join my visit', or 'help'.

---

**Result:** PASS  
Final completed steps: []  
Outcome: None  
Corrections: []  
Escalations: []
