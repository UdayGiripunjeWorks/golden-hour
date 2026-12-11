# Golden Hour: demo video script (about 3 minutes)

Record with the **Snipping Tool** (Windows 11: open it, choose the video camera icon, select the
browser window). Speak slowly. Use only the fake test cases. Do a full practice run first.

**Before recording**
- `python -m streamlit run app.py`, browser zoom at 125% so text is readable.
- Close other tabs. Turn notifications off (Focus assist).
- Keep `test_screenshots/gpay_style_clear.png` and File Explorer ready.

---

### Scene 1: the problem (0:00 to 0:20)
**Show:** the emergency screen in Marathi.
**Say:** "When someone in Vidarbha loses money to a scam, the first hour matters most, but most
victims panic, and the complaint portal is in English and asks for exact details. Golden Hour helps
them act in that hour, in Marathi, Hindi or English."

### Scene 2: emergency screen, no AI (0:20 to 0:40)
**Do:** click "हो, पैसे गेले". Switch language to English and back.
**Say:** "The first screen uses no AI at all. It works even with the internet off, because safety
advice should never depend on an AI being available."

### Scene 3: screenshot, read on the laptop (0:40 to 1:10)
**Do:** Extract details → Upload screenshot → `gpay_style_clear.png`. Open "Your own details", type
`Ramesh Patil`. Point at "What the AI will see".
**Say:** "The screenshot is read on this laptop with Tesseract. The victim's name, account and UPI ID
are replaced by labels before anything is sent. The scammer's UPI ID and the UTR stay, because the
complaint needs them. Across 122 test requests, no victim data reached the AI."
**Do:** Extract details. Show the confirmation table.
**Say:** "Python checks every value, and the victim must tick each one before it is used."

### Scene 4: the agent (1:10 to 1:45)
**Do:** Tell us what happened → Marathi → type `मला CBI कडून व्हिडिओ कॉल आला आणि मी 40 हजार पाठवले`
→ Start. Answer one question. Open "What the agent did".
**Say:** "The agent identifies the scam type and asks one question at a time. But the AI never acts
directly: it proposes actions, and Python allows only five tools, checks every argument, and never
lets it ask for an OTP or PIN. Here you can see each action and whether Python accepted it."

### Scene 5: the complaint (1:45 to 2:15)
**Do:** Complaint drafts → load case_001 if needed → fill a fake name → story → Make the drafts.
Show the cybercrime.gov.in tab and the bank letter.
**Say:** "The documents are fixed templates filled only with confirmed facts. The AI writes one short
paragraph, and Python checks that every number in it really came from the victim. In testing, a
prompt rule did not stop the AI from writing that a victim shared their OTP, so now code flags any
such sentence for the victim to confirm."

### Scene 6: evidence and the tamper test (2:15 to 2:45)
**Do:** Evidence folder → paste `Open RTO Challan.apk or visit sbi-yono-pan-update.xyz` → show the
red warnings. Upload the screenshot, add a timeline row, Make the evidence folder, Check.
Then in Paint add one dot to the saved screenshot, save, click Check again.
**Say:** "Links are checked without opening them. Every file gets a SHA-256 fingerprint. If anyone
changes even one pixel, the app detects it."

### Scene 7: results (2:45 to 3:00)
**Show:** the README results table on GitHub.
**Say:** "I tested it on 40 cases based on real scams from Vidarbha: 40 out of 40 on extraction,
zero data leaks, and every failure written up with how I fixed it. Thank you."

---

**After recording:** upload to YouTube as *Unlisted*, put the link at the top of the README
(replace "link to be added"), and add it to your resume next to the project.
