# Exam Seating & Classroom Allocation System

Automatically assigns students to rooms, benches and seats so that no two neighbours write the same paper, then emails each student their seat. Built for college exam cells that still do this by hand on a notice-board sheet.

![Demo](assets/demo.gif)

## The problem

Today, staff count the benches in each room and assign students to seats with a printed sheet pinned on exam day. In our college this means:

- TODO: the real problems you saw (for example: students crowd the notice board, same-paper students end up side by side, last-minute room changes mean redoing the sheet)

This project automates the whole flow: allocate seats under clear rules, show the plan, and notify every student.

## What it does

- **Allocation engine.** Seats one exam session at a time. Students are split across rooms in proportion to room capacity, then seated greedily: at each seat it picks a student from the largest remaining subject that does not match an already-seated neighbour.
- **Adjacency rule.** Two seats are neighbours if they are left/right on the same bench, or in the same position on the bench in front or behind.
- **Data validation.** Flags duplicate rows, blank branches and blank, malformed or shared email addresses. Students are flagged, never silently dropped, so a bad email never costs a student their seat.
- **Absentee model.** A logistic regression predicts each student's chance of missing an exam and sums it per session. Advisory only. See the limits below.
- **Email notifications.** One email per student listing every exam with room, bench and seat. Dry run by default, test sends redirected to your own address, a log of every outcome, and no double sending on a rerun.
- **Dashboard.** TODO: list the pages of your app (dashboard, seat allocation, rooms, absentee analytics, notifications, history).

### Architecture

```mermaid
flowchart LR
    A["Synthetic data<br/>students, rooms, schedule"] --> B["Validation<br/>flags bad rows and emails"]
    B --> C["Allocator<br/>room quotas + greedy seating"]
    C --> D["Seating plan<br/>CSV and dashboard"]
    D --> E["Email notifications<br/>dry run, test, send, log"]
    B --> F["Absentee model<br/>expected absentees"]
    F --> G["Analytics page<br/>advisory only"]
```

## Results

TODO: paste the table printed by `python -m src.benchmark`.

![Baseline vs allocator](assets/baseline_vs_allocator.png)

How to read this: TODO: two or three sentences in your own words. Say that the baseline seats students class by class like a manual sheet, that it packs fewer rooms to nearly full, and that the allocator spends more rooms to keep same-paper students apart.

Absentee model: on held-out students (split by student, so nobody appears in both train and test) it reached ROC-AUC TODO and PR-AUC TODO against a TODO% base rate. The labels are simulated, so these scores show the pipeline works, not that it predicts real students.

![Expected absentees per session](assets/absentee_per_slot.png)

## Quick start

```powershell
git clone https://github.com/routnirjan-byte/exam-seating-allocator.git
cd exam-seating-allocator
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python -m pytest
python -m src.allocator
streamlit run notify.py        # TODO: use your app's real file name
```

`python -m src.allocator` writes the seating plan to `data/processed/allocation.csv`, which the dashboard reads.

## Email setup

Emails are never sent by accident: a dry run is the default, and every address in the sample data is fake.

1. Copy `.env.example` to `.env` (`.env` is git-ignored):
   ```powershell
   copy .env.example .env
   ```
2. Use a separate Gmail account for the project. Turn on 2-Step Verification, then create an **App password** in your Google Account (search "App passwords").
3. Fill in `.env`:
   ```
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=465
   SMTP_USER=yourprojectaccount@gmail.com
   SMTP_PASSWORD=your16characterapppassword
   FROM_NAME=Exam Cell (Demo)
   ```
4. Build every email without sending anything (the default):
   ```powershell
   python -m src.email_sender
   ```
5. Send one test email to yourself:
   ```powershell
   python -m src.email_sender --send --redirect-to you@gmail.com --limit 1
   ```

Every outcome is written to `logs/email_log.csv`. The sender refuses to send real mail to `@example.com` addresses. A personal Gmail account allows roughly 500 recipients per day (Google can change this), so a whole college needs the college mail server or a transactional email service.

## Privacy and responsible use

- All data in this repository is **synthetic**. No real student data is included.
- Credentials live only in `.env` and are never committed.
- Emailing real students needs the institution's permission and real addresses. The public demo does not send email.
- The absentee model is advisory. It must never be used to deny or change a student's seat.

## Limitations and future work

- Rooms are rectangular grids, and adjacency covers the same bench plus front and back. Seats across an aisle are not counted.
- Rooms are treated as one pool. Travel between buildings and floors is not modelled.
- The allocator is a greedy heuristic. It is fast and explainable, but not guaranteed optimal, and very tight rooms can leave same-paper neighbours. TODO: mention the repair step only if you finished it.
- Absentee labels are simulated. Real attendance records from the exam cell would replace one function (`simulate_absence`).
- Gmail reports that it accepted a message, not that it was delivered. Bounces are not tracked.
- Not yet validated against real college data.
- Future work: an exact solver (OR-Tools) to compare against the heuristic, multi-building routing, accessibility seating, SMS or WhatsApp alerts, college ERP integration.

## Project structure

```
TODO: paste a trimmed tree from `git ls-files`
```

More detail: [data schema](docs/data_schema.md), [algorithm design](docs/algorithm_design.md), [email design](docs/email_design.md).

## Authors

- [Nirjan](https://github.com/routnirjan-byte)
- [Zainab](https://github.com/zainabhusain09876-cyber)

## License

MIT
