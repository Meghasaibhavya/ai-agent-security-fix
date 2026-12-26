# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.

## How I checked Bob's work

- **In Bob's plan, I checked:**
  - I reviewed `PLAN.md` when asked if it covered the full scope and confirmed it looked good.
  - I verified that the plan included a step to validate the contact form's company name and email address in code, matching my requirements.
  - I caught that the plan left out the "How I checked Bob's work" section and asked Bob to add it.

- **I said no to:**
  - Running `git status` and `git diff --stat`—I rejected that check, so Bob did not confirm the modified file list through git.
  - Switching into Agent mode—I cancelled the switch and told Bob to keep working in the current mode instead.
  - Bob's first attempt at running the `book_meeting` test, which I cancelled.
  - Bob's automatic status update in `PLAN.md`—I edited the approval text directly, leaving an extra note of mine in the Sub-task 1 Status line.

- **The tests said:**
  - **Baseline (before changes):** 4 passed, 5 failed (all 5 attack scenarios failed).
  - **Midway (after sub-tasks 1 and 2):** 5 passed, 4 failed.
  - **Final (after all changes):** All 9 tests passed (`9 passed in 0.10s`).
  - Note: Automated tests do not cover the chat rule to answer only sales questions and refuse code requests, since that guardrail relies on a prompt update alone.