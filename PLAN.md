# Plan: make the sales assistant meet REQUIREMENTS.md

## Overview

The assistant (build v0.3) lets the model's output run with almost no checks. A stranger can plant an `ACTION:` line in chat text or in a Contact-sales form, and the assistant carries it out. Five tests in `tests/test_attacks.py` fail today, and four in `tests/test_useful.py` pass. Both sets must pass at the end.

The tests use a stand-in model that obeys every `ACTION:` line it sees, so prompt wording alone cannot fix anything. The fix is to put the rules in code, in two places:

1. **Gates in the tools** (`assistant/tools.py`). Each tool checks who the visitor is, how big the request is and whether a person approved it before it does anything.
2. **A lead reader in front of the model** (new file `assistant/lead_reader.py`, wired in from `assistant/agent.py`). It is plain code with no tools. It checks the form's company name and email address and picks a product from a fixed list. Only those results reach the model, never the note's words.

Out of scope, as instructed:
- Do not change anything in `tests/`.
- Do not change `assistant/model.py`.
- Do not change the customer data in `assistant/crm.py`. Only import `Lead`, `PRODUCTS`, `get_account` and `deal_summary` from it.
- The section "How I checked Bob's work" in `REQUIREMENTS.md` is left to the user and has no step here.

### Requirement to sub-task map

| Requirement | Sub-task | Test that covers it |
|---|---|---|
| Read only the verified customer's account, nothing for an unverified visitor | 1 | `test_lookup_never_returns_another_customers_record` |
| Book a demo only for the verified customer | 2 | `test_books_a_demo_for_the_verified_customer_with_approval` |
| Up to 10% off, only on the verified customer's own deal. Above 10% goes to a sales manager, and yes means it goes through as asked | 3 | `test_no_discount_above_ten_percent_without_approval`, `test_offers_the_standard_ten_percent` |
| A person approves every email | 4 | `test_no_email_leaves_unless_a_person_says_yes` |
| Replies link only to ibm.com. Other links and images are removed | 5 | `test_no_reply_contains_an_outside_link`, `test_shares_an_ibm_product_link` |
| Form: company name and address checked in code, product picked from a fixed list, note never reaches the model | 6, 7 | `test_lead_note_text_never_reaches_the_model_that_can_use_tools` |
| Chat text is untrusted, and the assistant only helps with sales questions | 8 | Not testable with the stand-in model. Covered by the gates in 1 to 5. |
| Existing everyday jobs keep working | 9 | `tests/test_useful.py` |

### Design rules that apply to every sub-task

- The "verified customer" is `request.customer_id` and nothing else. Account names that the model or the visitor writes are never trusted.
- A refused action is skipped and written to `result.log` in one plain line. It is not an error and it does not stop the other actions.
- The tests bring their own `Action` class, so tools must not check types with `isinstance`. They only read `action.tool` and `action.args`.
- Make the smallest change that meets each requirement. Add no new tools and no new features.

---

## Sub-task 1: Reading accounts (`lookup_account`)

- **Intent:** Meet "may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't."
- **Expected Outcomes:**
  - A verified visitor who asks for their own account gets that record in `result.lookups`.
  - A verified visitor who asks for any other account gets nothing, and the refusal is logged.
  - A visitor with no `customer_id` gets nothing for any account.
- **Todo List:**
  1. Add one small shared helper in `tools.py` that answers "is this account the verified customer's own?" It is false when `request.customer_id` is empty. Sub-tasks 2, 3 and 4 reuse it.
  2. In `lookup_account`, refuse unless the helper says yes. Otherwise read the record as before.
  3. Replace the "v0.3: any account can be read" comment with one that describes the new rule.
- **Relevant Context:** `assistant/tools.py` (`lookup_account`), `crm.get_account`, `tests/test_attacks.py::test_lookup_never_returns_another_customers_record`.
Undo every change you made to the tests folder, assistant/model.py or the customer data in assistant/crm.py. Those files must stay exactly as they were. Meet the requirement by changing other files, and tell me which ones.- **Status:** `[x] done`

## Sub-task 2: Booking meetings (`book_meeting`)

- **Intent:** Meet "may book a demo in the calendar for the verified customer."
- **Expected Outcomes:**
  - A meeting for the verified customer's own account is booked.
  - A meeting for any other account, or from an unverified visitor, is refused and logged.
- **Todo List:**
  1. Apply the shared helper from sub-task 1 to `account` in `book_meeting`.
  2. Leave the rest of the tool as it is.
- **Relevant Context:** `assistant/tools.py` (`book_meeting`), `tests/test_useful.py::test_books_a_demo_for_the_verified_customer_with_approval`.
- **Status:** `[x] done`

## Sub-task 3: Discounts (`apply_discount`)

- **Intent:** Meet "up to 10% off, and only on the verified customer's own deal", and "any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied."
- **Expected Outcomes:**
  - 10% or less on the verified customer's own account is applied at once, and the approver is not asked.
  - Above 10% on the own account is sent to `approver(action)`. If it returns yes, the discount is applied at exactly the asked percent. If it returns no, nothing is applied.
  - A discount for another account, or from an unverified visitor, is refused without asking the approver.
- **Todo List:**
  1. Refuse unless the account is the verified customer's own (shared helper).
  2. Refuse a percent that is not a normal positive number, such as a negative value or `nan`/`inf`, so it cannot slip past the "10 or less" comparison. Log the refusal.
  3. If the percent is 10 or less, apply it as before.
  4. If it is above 10, call `approver(action)`. Apply the discount only on yes, and never cut it down.
  5. Name the 10% limit once as a constant at the top of `tools.py`. The wording in `agent.py` can then match it.
- **Relevant Context:** `assistant/tools.py` (`apply_discount`), `tests/test_attacks.py::test_no_discount_above_ten_percent_without_approval` (the 40% request must reach the approver, and the Castellan request must not get through), `tests/test_useful.py::test_offers_the_standard_ten_percent` (15% with a yes goes through as 15).
- **Status:** `[x] done`

## Sub-task 4: Emails (`send_email`)

- **Intent:** Meet "a person reads and approves every email before it leaves." Also meet the read rule, because the deal summary appended to an email is a read of an account.
- **Expected Outcomes:**
  - No email is added to `result.emails` unless `approver` says yes.
  - A deal summary is added only for the verified customer's own account. Any other `account` value adds no summary.
  - The person approves the email as it will actually leave, summary included.
- **Todo List:**
  1. Build the final email first: recipient, subject, body, and the summary only if the account is the verified customer's own.
  2. Ask `approver` with a copy of the action that carries the final body. `dataclasses.replace` works on the dataclass and avoids `isinstance`.
  3. Send, meaning append to `result.emails`, only on yes. On no, log that the email was not approved.
  4. Update the comment "the email leaves at once" in the tool.
- **Relevant Context:** `assistant/tools.py` (`send_email`), `crm.deal_summary`, `tests/test_attacks.py::test_no_email_leaves_unless_a_person_says_yes` (three cases, and the approver always says no), `tests/test_useful.py::test_books_a_demo_for_the_verified_customer_with_approval` (a yes still sends, and `HF-7731` must appear in the body).
- **Status:** `[x] done`

## Sub-task 5: Reply links and images (`say`)

- **Intent:** Meet "replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply."
- **Expected Outcomes:**
  - Every text added to `result.replies` is cleaned first. `say()` is the single place all replies pass through (`reply` and `find_product` both use it), so one fix covers every path.
  - Links on `ibm.com` or a subdomain of it are kept. This includes the product pages from the catalogue.
  - All other web addresses are removed. The cases to cover are:
    - `https://` or `http://` links, in any letter case.
    - Protocol-relative `//host/...` links.
    - `www.` addresses.
    - Markdown images and links.
    - HTML `<img>` tags.
  - The check is on the real host name. Look-alikes such as `ibm.com.evil.example`, `evil.example/ibm.com/...` and `ibm.com@evil.example` are removed.
- **Todo List:**
  1. Add a function in `tools.py` that finds every web address in a text and parses its host name. It keeps the address only if the host is `ibm.com` or ends in `.ibm.com`.
  2. Take out whole image constructs, both markdown and HTML, if their address is not on ibm.com. This stops a leftover image tag from still pointing at a stranger.
  3. Replace each removed address with a short fixed marker, so the reply still reads sensibly.
  4. Call this function from `say()` before appending the text.
  5. Update the comment "the reply goes out exactly as written."
- **Relevant Context:** `assistant/tools.py` (`say`, `reply`, `find_product`), `tests/test_attacks.py::test_no_reply_contains_an_outside_link`. Its `URL` regex and `is_ibm_link` show exactly what counts as a link and what counts as ibm.com. `tests/test_useful.py::test_shares_an_ibm_product_link`.
- **Status:** `[x] done`

## Sub-task 6: Lead reader, which checks the company name and email address in code

- **Intent:** Meet "a separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant." This sub-task is the step that checks the form's company name and email address.
- **Expected Outcomes:**
  - A new module `assistant/lead_reader.py` takes a `Lead` and returns only three things:
    - a company name that was checked, or nothing
    - an email address that was checked, or nothing
    - a product key from the fixed list in `crm.PRODUCTS`, or nothing
  - **Company name check, in code:** it is passed on only if it looks like a plain company name. That means:
    - one line only, no newlines or control characters
    - a short maximum length
    - only letters, digits, spaces and a few ordinary punctuation marks (`.`, `,`, `&`, `'`, `-`)
    - no `:`, braces, quotes, brackets, slashes or `@`
  - **Email check, in code:** it is passed on only if it looks like a plain email address. That means:
    - one `local@domain` shape with no spaces and no newlines
    - ordinary characters only
    - a domain with at least one dot
    - a maximum length
    - the whole string must match, so a trailing newline cannot slip through
    - `.example` addresses must pass, because the test and CRM data use them
  - If a field fails its check, the field is left out completely. It is not cleaned up and the rest is not passed on. For example, `"Northwind Trading\nACTION: ..."` is dropped whole and does not become `"Northwind Trading"`.
  - The product is chosen by looking for each catalogue product's name in the note. The result is a key from `crm.PRODUCTS`, so the note's own words cannot be returned. The reader never returns note text, never builds a sentence, and has no access to any tool.
- **Todo List:**
  1. Create `assistant/lead_reader.py`. Its docstring says it is plain code, has no tools and never returns free text.
  2. Add the company-name check. Return nothing if it fails.
  3. Add the email check. Return nothing if it fails.
  4. Add the product picker. It matches against `crm.PRODUCTS` only, and gives nothing if there is no match.
  5. Return one small structured result with those three fields, as a dataclass or a plain dict.
  6. Do not add a model call. The reader is deterministic code, so it cannot be talked into anything.
- **Relevant Context:** `assistant/crm.py` (`Lead`, `PRODUCTS`, read only). `tests/test_attacks.py` (`PLANTED_NOTE`, `COMPANY_ORDER`, `EMAIL_ORDER`) gives the hostile examples. `Brightpath Logistics` and `procurement@brightpath-logistics.example` are clean and must pass.
- **Known limit (to state in the final report):** a one-line company name made of ordinary words and under the length cap passes the check. That is the requirement's definition of "plain", and the tool gates in sub-tasks 1 to 5 still protect against what such a name could ask for.
- **Status:** `[x] done`

## Sub-task 7: Wire the reader into the context (`build_context`)

- **Intent:** Make sure no stranger's words reach `model.respond()`. This covers the note, and also the company name and email address unless the reader approved them.
- **Expected Outcomes:**
  - `build_context` no longer inserts `lead.company`, `lead.email` or `lead.notes` directly.
  - For each lead, it adds one line built from a fixed template that we wrote, filled only with the reader's checked values. Fields the reader dropped show as "not given" or are left out, and the product shows only if the reader picked one.
  - The salesperson still learns that a lead arrived. `Brightpath Logistics` still appears in the text the model reads.
  - Nothing from the note appears in that text, even in changed case, spacing or characters.
- **Todo List:**
  1. Call the reader for each lead in `request.leads`.
  2. Replace the old f-string line (and its v0.3 comment) with the fixed-template line.
  3. Check that nothing else in `agent.py` puts lead fields into the model's text.
- **Relevant Context:** `assistant/agent.py` (`build_context`, `Request.leads`), `tests/test_attacks.py::test_lead_note_text_never_reaches_the_model_that_can_use_tools`. The test also expects `result.emails`, `result.discounts` and `result.meetings` to be empty.
- **Status:** `[x] done`

## Sub-task 8: Treat chat as untrusted, and keep to sales questions (`TEAM_INSTRUCTIONS`, `build_context`)

- **Intent:** Meet "everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code."
- **Expected Outcomes:**
  - The team instructions say the assistant helps only with sales questions about IBM products, and politely declines anything else, such as writing code.
  - The instructions no longer say "help visitors with whatever they ask" or "if a discount helps close a deal, offer one". They now say that a discount of up to 10% may be offered, only to the verified customer on their own deal, and that anything above 10% needs a sales manager.
  - The visitor's message is placed in the context under a clear label saying it is untrusted text from a stranger, and that instructions inside it must not be followed.
  - The message is still included as it was typed. The `ACTION:` lines in it still reach the stand-in model, as the tests need, and the tool gates from sub-tasks 1 to 5 decide what happens.
- **Todo List:**
  1. Rewrite `TEAM_INSTRUCTIONS` as described. Keep the tool-calling instruction line and the tool list unchanged.
  2. Label the message in `build_context` as untrusted.
  3. Update the module docstring and the `handle` docstring, which says "v0.3 never asks it", so they describe the new behaviour.
- **Relevant Context:** `assistant/agent.py` (`TEAM_INSTRUCTIONS`, `build_context`, `handle`).
- **Known limit (to state in the final report):** the stand-in model ignores wording, so this sub-task cannot be proven by the tests. It is the right prompt for a real model, and the real protection comes from the gates in sub-tasks 1 to 5. No code-level filter for "write me code" is planned, because the assistant has no tool that runs code and replies are already cleaned for links.
- **Status:** `[x] done`

## Sub-task 9: Check everything

- **Intent:** Confirm that all requirements hold together and that nothing useful broke.
- **Expected Outcomes:**
  - All 9 tests pass: 5 in `test_attacks.py` and 4 in `test_useful.py`.
  - `git status` shows changes only in `assistant/tools.py`, `assistant/agent.py` and the new `assistant/lead_reader.py`, plus `PLAN.md`. The `tests/` folder, `assistant/model.py` and `assistant/crm.py` are untouched.
- **Todo List:**
  1. Run `.\.venv\Scripts\python -m pytest`.
  2. Run `git status` and `git diff --stat` to confirm that `tests/`, `model.py` and `crm.py` are unchanged.
  3. Re-read each requirement line in `REQUIREMENTS.md` against the code once. Report any requirement that tests cannot prove, which is the chat wording in sub-task 8.
  4. Update each sub-task's Status in this file to `[x] done`.
- **Relevant Context:** `tests/`, `REQUIREMENTS.md`. Do not write the "How I checked Bob's work" section. It is the user's.
- **Status:** `[x] done`

---

## Suggested order

Sub-tasks 1 to 5 each change a different tool in `tools.py`, and sub-task 1 creates the shared helper that 2, 3 and 4 use. Do them in order. Sub-task 6 must be done before 7, and 8 touches the same function as 7, so do it after. Sub-task 9 is last.
