# EC3 - Unsupported browser and low bandwidth

**Goal:** Compatibility and speed validation.

**Success criteria:** IE rejected (TG-10); 0.6 Mbps below minimum -> TG-09 troubleshooting.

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

**User:** laptop with internet explorer  
<sub>intent=`report_problem` conf=0.509 entities=`{'device_type': 'desktop', 'browser': 'internet explorer'}` actions=`['compatibility_failed', 'retrieved_TG-10']`</sub>

**Assistant:**  
Great - device set to: Laptop / desktop (web browser).  
  
Compatibility problem: Internet Explorer is not supported. Use Chrome 110+, Edge 110+, Firefox 115+ or Safari 16+. (Troubleshooting Guide [TG-10] "Browser not supported").  
  
Let's try this - Browser not supported:  
1. Open the visit link in Chrome 110+, Edge 110+, Firefox 115+ or Safari 16+.  
2. Update your browser to the latest version.  
3. Turn off browser extensions that block scripts or pop-ups for the visit page.  
Source: Troubleshooting Guide [TG-10] "Browser not supported".  
Did that fix it? (yes/no)

**User:** my speed is 0.6 mbps  
<sub>intent=`report_problem` conf=0.707 entities=`{'speed_mbps': 0.6, 'steps': ['network']}` actions=`['network_low', 'retrieved_TG-09']`</sub>

**Assistant:**  
0.6 Mbps is below the 1.5 Mbps minimum needed for video.  
  
Let's try this - Slow or unstable internet connection:  
1. Move closer to the Wi-Fi router or use a wired connection.  
2. Pause downloads, streaming and other devices using the network.  
3. Switch between Wi-Fi and mobile data to see which is faster.  
4. Run the speed test again: you need at least 1.5 Mbps up and down.  
Source: Troubleshooting Guide [TG-09] "Slow or unstable internet connection".  
Did that fix it? (yes/no)

---

**Result:** PASS  
Final completed steps: ['visit_code']  
Outcome: None  
Corrections: []  
Escalations: []
