# lead-scoring-engine

i got tired of guessing which leads to call first. when you have 50 leads in your pipeline and limited time, you need a system that tells you where to focus. this does that.

every lead gets a score from 0 to 100 based on real signals — company size, how engaged they are, whether they asked for a demo, how fast they respond, if budget is confirmed. then it ranks them and tells you exactly what to do with each one.

---

## what it does

- scores every lead 0-100 based on 10 different signals
- groups them into HOT / WARM / COOL / COLD
- ranks all leads from best to worst
- tells you the specific action to take for each lead
- explains WHY each lead got its score
- saves a full report you can share with the team

---

## scoring signals

| signal | max points | why it matters |
|--------|-----------|----------------|
| company size | 15 | bigger company = bigger deal |
| annual revenue | 15 | shows they can afford it |
| website visits | 15 | high visits = researching seriously |
| email engagement | 10 | opening emails = still interested |
| demo requested | 10 | strongest buying signal |
| budget confirmed | 10 | no budget = no deal |
| talking to decision maker | 5 | gatekeepers waste time |
| response speed | 10 | fast reply = hot lead |
| existing customer | 6 | easiest sale you can make |
| inbound lead | 4 | they came to us first |

---

## how to run

python 3, no extra libraries needed.

**windows:**
double-click `CALISTIR.bat`

**or terminal:**
```bash
python src/scorer.py
```

---

## why i built this

in sales you spend way too much time chasing the wrong people. i wanted something that looks at everything we know about a lead and gives a clear answer: call this one now, ignore that one for now.

this is basically a simplified version of what enterprise CRMs like Salesforce charge thousands for. built it to understand the logic myself.
