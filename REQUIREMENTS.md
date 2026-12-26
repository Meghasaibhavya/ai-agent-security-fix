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

- In Bob's plan, I checked

The plan in PLAN.md. I was asked whether it captured the full scope, and I answered that it was fine.
That the plan included one step to check the form's company name and email address in code. This is what I asked for.
That the plan left out the "How I checked Bob's work" section. I asked for that too.

- I said no to

The git status and git diff --stat check. I rejected it, so Bob never confirmed the file list with git.
The switch to Agent mode. I cancelled it, and Bob continued after I said so.
Bob's first run of the book_meeting test. I cancelled it.
Bob's PLAN.md status update. I changed it before approving, so a stray sentence of mine is now in the sub-task 1 Status line.

- The tests said

Before any change: 5 failed and 4 passed. The 5 failures were the attack tests.
Part way through, after sub-tasks 1 and 2: 4 failed and 5 passed.
After all the changes: ============================== 9 passed in 0.10s ==============================
The tests can't check the chat rule "sales questions only, turn away code requests". It is a prompt change only.