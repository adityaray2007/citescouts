# CiteScout: Demonstration Reel Video Script & Storyboard
**Target Length:** 115 seconds (within the mandatory 90–150 second window)  
**Host / Voiceover:** Aditya Ray (Team Lead) or Teammate  
**Video Upload Target:** Unlisted YouTube Link or Public Google Drive Link  

---

## Storyboard & Timing Breakdown

| Time Code | Section | Screen Visual | Spoken Voice-Over Script |
| :--- | :--- | :--- | :--- |
| **0:00 – 0:10** *(10s)* | **1. The Problem** | Split screen: A student writing a research paper, alongside a headline: *"44% of Indian Students use GenAI, but 55% of Citations are Fabricated"* and the Supreme Court 2026 judgment headline. | *"Over 44% of Indian college students use generative AI for academic assignments. But 55% of LLM citations are completely fabricated, even leading to court orders being overturned in 2026. Students and analysts need verifiable research, not plausible hallucinations."* |
| **0:10 – 0:45** *(35s)* | **2. Prompt Experiment (Before vs After)** | **Screen 1 (Before):** Show `prompts/v1/baseline_prompt.txt` pasted into ChatGPT.<br>**Highlight:** Vague output, hallucinated URL, self-verification that falsely marks fake claims as "SUPPORTED".<br><br>**Screen 2 (After):** Show the decoupled 4-stage chain (`P1` to `P4`) in CiteScout. | *"Here was our Milestone 1 baseline: a single prompt asking the LLM to plan, search, write, and verify all at once. In 7 out of 10 runs, it completely failed—inventing fake URLs and falsely certifying its own errors.<br><br>For Milestone 2, we re-engineered this into an orthogonal 4-stage pipeline: separating Query Planning from Grounded Evidence Extraction, and introducing an independent NLI Verifier prompt that audits each sentence like a forensic judge."* |
| **0:45 – 1:35** *(50s)* | **3. Working Live Demo** | Screen recording of the **Streamlit Web Application** (`code/app.py`).<br>1. Select *Preset 1: Impact of GenAI on Academic Integrity*.<br>2. Click **Run CiteScout**.<br>3. Show Tab 1: 3 decomposed sub-investigations.<br>4. Show Tab 2: Extracted evidence cards with verbatim quotes.<br>5. Show Tab 3: Synthesized brief with inline `[n]` citations.<br>6. Show Tab 4: Autonomous Citation Audit with green `SUPPORTED` badges and 0% hallucination rate. | *"Now let's see CiteScout live in our Streamlit prototype. We input an inquiry on GenAI academic integrity.<br><br>First, Prompt P1 decomposes the topic into 3 orthogonal sub-questions with targeted academic keywords.<br><br>Second, Prompt P2 extracts grounded evidence cards, capturing verbatim quotes directly from primary sources.<br><br>Third, Prompt P3 drafts a concise brief with strict bracketed citations.<br><br>Finally, Prompt P4 audits every single sentence using Natural Language Inference. Look at these audit badges: each claim is cross-checked against the verbatim proof. If a claim lacks proof or drifts, it is immediately flagged."* |
| **1:35 – 1:50** *(15s)* | **4. Progress & Milestone 3 Next Steps** | Show the **Benchmark Test Suite Tab** (12/12 test cases passing) and the GitHub Repository tree. | *"All 5 modules are fully functional today, successfully passing our 12 benchmark test cases across normal, edge, and invalid inputs.<br><br>For Milestone 3, we are integrating live Semantic Scholar and arXiv APIs, and adding dual-model cross-checking between Gemini and Claude. Thank you!"* |

---

## Recording Tips for the Team:
1. **Screen Resolution:** Record in 1080p (1920x1080) at full screen with browser zoom at 110% for crystal clarity.
2. **Audio:** Speak clearly with an external mic or earphones; maintain an energetic, confident academic tone.
3. **Exact Duration:** Keep total video runtime between **90 and 150 seconds** (target: 115 seconds). Note the exact seconds down to enter at **Q14** in the submission form!
4. **Permissions:** Upload as **Unlisted on YouTube** or **Google Drive with "Anyone with link can view"**. Test in Incognito before pasting the link!
