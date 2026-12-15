---
title: "PRD: AI'll handle it"
status: final
created: 2026-11-07
updated: 2026-12-14
inputs:
  - ../../briefs/brief-aill-handle-it-2026-09-23/brief.md
  - ../../briefs/brief-aill-handle-it-2026-09-23/addendum.md
  - ../../briefs/brief-aill-handle-it-2026-09-23/tilbakemelding-product-brief.md
  - ../../research/user-voice-wedding-website-pre-prd-2026-11-06/research.md
  - ../../research/user-voice-wedding-website-pre-prd-2026-11-06/pre-prd-discovery.md
---

# PRD: AI'll handle it

> Every decision behind this document is logged in `.memlog.md`. UX and technical depth is in `addendum.md`, and the reviews are in the `review-*.md` and `reconcile-*.md` files.
>
> References in square brackets show where a requirement comes from:
> - **UJ-n:** a user journey in section 4.
> - **C, D, Q:** decisions and questions in `pre-prd-discovery.md`.
> - **R x.y:** a section of `research.md`.
> - **brief:** the product brief.
> - **review:** a finding from the PRD reviews and source checks on 2026-11-07. A name after the colon says which one, for example *pre-mortem*.
> - **GDPR Art. n:** an article of the GDPR.
> - **No tag:** written and confirmed in the PRD discussion on 2026-11-07.
>
> **[2027]** is not a source. It marks a requirement that is built for production, before invitations go out (section 3.2).
>
> IDs never change. Requirements added later take the next free number, so some appear out of order, such as SM-11 to SM-13 and FR-70 to FR-78.
>
> Quoted interface texts, such as "Send answer", are English working labels. The site is in Norwegian (NFR-6), and the UX phase sets the final wording.

## 1. Overview

### What we are building

*AI'll handle it* is a wedding website that is also the invitation. The site itself has no AI features.

- **The wedding.** Rikke and Valdemar marry at **Strandebarm kirke** on **Saturday 27 May 2028**. The celebration and weekend stay are at **Hardingasete in Hardanger**, from Friday 26 to Sunday 28 May.
- **For guests.** About **70 guests** each get a personal link. A household answers together through it: who is coming, which days, which meals, whether they stay in a cabin, and allergies. Guests see what each option costs, the household total and how to pay. For questions, they call or message the couple.
- **For the couple.** The couple and their helpers get one overview of everything.

### The problem it replaces

Today a wedding like this is run with a photo invitation on Messenger, answers in free text and an Excel sheet kept by hand. That means chasing guests for answers, miscounting meals, beds and allergies, and having no record of who has paid.

### Who it is for

- **Guests.** All ages, many of them older and not used to technology, and a few who don't read Norwegian. Most only want the practical details.
- **Households.** A couple or a family. Each person has their own link, and any one of them answers for everyone.
- **The couple, Rikke and Valdemar.** They can change everything, and they pass the final numbers to Hardingasete.
- **Helpers.** The toastmaster, maid of honour and best man. They can see everything but change nothing.
- **The examiner.** Runs the course version locally by following the README.

### Two deliveries

| | Course version (v1) | Production |
|---|---|---|
| When | Tier 1 by 27 November 2026 (section 3.1a); usability test in the first week of December; feature freeze on 10 December; delivery in mid-December 2026 (IBE160) | Online and ready by 1 November 2027 (section 3.2); invitations around December 2027; the wedding on 27 May 2028; data deleted by 31 August 2028 |
| Data | Fictional guests only | Real guests, stored in the EU/EEA |
| How it runs | Locally, following the README | Hosted, paid for by the couple |

### What matters most

Rikke's own priority is that **it must work**:

- The couple must never have to send a new invitation by hand because the site failed.
- It must be simple for guests.
- The answers must be easy for the couple to read and trust.

## 2. Goals and success metrics

### Course version (mid-December 2026)

| ID | Metric | Target | How it is checked |
|---|---|---|---|
| SM-1 | The guest flow works from start to finish on a phone (UJ-1, UJ-2). | Every step works | Automated tests and a written manual test plan |
| SM-2 | The admin counts match an expected-results list worked out by hand. | 100% | Automated tests (FR-69) |
| SM-3 | An older relative completes a household RSVP without help, and the answers match the task they were given. | Under 10 minutes, no wrong answers | Usability test in the first week of December 2026, with fictional data, run locally on Rikke's machine (decided by Rikke 2026-11-23) |
| SM-4 | The couple finds any number Hardingasete asks for. | Under 1 minute | Usability test |
| SM-5 | Someone new to the project installs and runs the app and the tests by following the README. | Within 15–20 minutes, no help | A trial run on a clean machine before delivery |
| SM-11 | Answers lock for guests at the deadline, while the couple can still change them. | Works at the boundary | Automated tests (FR-41, FR-42, FR-63) |
| SM-12 | ~~A guest's question shows in the admin area, and is printed in the terminal when no email key is set.~~ **Removed 2026-11-15** with FR-43 to FR-45. | — | — |
| SM-13 | Every working session with AI is logged, with the key prompts and what was accepted, changed or rejected. | Every session | Session logs in `.logs/`, used in the reflection report [brief] |

### The real wedding (2027–2028, not measured in the course)

| ID | Metric | Target |
|---|---|---|
| SM-6 | Invitations the couple must resend by hand because the site failed | Zero |
| SM-7 | Households that answer before the deadline without being chased | 90% |
| SM-8 | Allergy or bed mistakes in the numbers given to Hardingasete | Zero |
| SM-9 | Times the couple opens Excel for guest logistics | Never |
| SM-10 | Guests asking about something the site already answers | Few |

### Counter-metrics

These guard against reaching the targets above in the wrong way:

- **CM-1: Answers the couple must correct after a phone call.** A fast RSVP is worthless if many answers have to be fixed by hand. Many corrections mean the form is unclear.
- **CM-2: Guests who needed help to answer.** A high response rate is not a success if the couple had to fill in the answers for people.
- **CM-3: Payment mismatches.** Many "I have paid" reports without a matching payment mean the payment instructions are unclear.
- **CM-4: Consent is never pushed.** The allergy consent rate is not a goal. Nothing is ticked in advance, and the RSVP works without consent.

## 3. Scope

### 3.1 Course version v1 (mid-December 2026)

Every functional requirement in section 5 is in v1, except those marked **[2027]** or listed under If time (section 3.3).

### 3.1a Priority within v1

The course version is built in three tiers, so that the most important part works first and v1 is never left half-finished. [review: teacher feedback, sensorveiledning]

| Tier | Done by |
|---|---|
| **1. The usability-test build** | Friday 27 November 2026 |
| **2. The complete course version** | Thursday 10 December 2026, then feature freeze |
| **3. Cut first** | Only if time allows |

**Tier 1, the usability-test build:**

- **Foundation, built first:** the expected-results list and test data (FR-68, FR-69, FR-72), the admin accounts in the test data (FR-47), and one command to run the app and one to run the tests.
- **The guest flow:** FR-1 to FR-16, FR-21 to FR-29 (FR-29 moved from tier 2 on 2026-11-16, see section 10), FR-32 to FR-34, FR-41, FR-70, FR-71, FR-78 and the rules in FR-73 to FR-75. FR-17 and FR-18 were removed (section 5).
- **A simple admin view:** the couple's login (FR-46), the summary (FR-54, FR-55), a simple full overview (FR-57) and the allergy list (FR-58).

**Tier 2, the complete course version,** in this order:

1. Changing answers, the lock and overrides (FR-37 to FR-39, FR-42, FR-63, FR-64).
2. ~~Questions (FR-43 to FR-45).~~ Removed 2026-11-15.
3. Payments (FR-35, FR-36, FR-59 to FR-61).
4. "Needs attention", the guest list and the helper role (FR-56, FR-49, FR-51, FR-46).
5. FR-19, FR-20, FR-30, FR-66 and the full text for FR-9 and FR-10.

**Tier 3, cut first:** FR-50 (moving a guest), FR-53 (a new link), FR-31 (consent registered by the couple), FR-65 (price warning), FR-48 beyond basic responsive pages, and slowing down repeated wrong-link attempts (NFR-4) if the chosen technology doesn't provide it.

Anything in tier 3 that isn't done by 10 December moves to [2027], and the change log (section 10) says why. After the feature freeze, only bug fixes, tests and documentation are added.

### 3.2 Before invitations go out (2027)

**Ready date: 1 November 2027.** By then, every requirement marked [2027] is done and the pilot below has passed. After that, only fixes are made until the wedding. [review]

**Setup**

- **Hosting and domain.** Production hosting in the EU/EEA. The domain is fixed, and the site is live on it with HTTPS, at least a month before invitations. The domain and the hosting are paid until at least 1 September 2028.
- **Prices.** Invitations are not sent until Hardingasete's 2028 prices are confirmed.
- **Real settings.** Real prices, deadline, contact details and payment details entered as settings.
- **Agreements.** A data processing agreement with the hosting provider. (An email provider is no longer needed, since FR-43 to FR-45 were removed on 2026-11-15.)
- **Vipps.** A fresh check of Vipps terms and prices.
- **Django upgrade.** Upgrade from Django 6.1 to 6.2 LTS (out 6 April 2027), because 6.1 loses security support in December 2027 ([issue #13](https://github.com/IBE160-2026/G26-dvergsdal/issues/13), architecture).
- **Deferred requirements.** The requirements marked [2027] in section 5.

**Keeping the site alive** [review: pre-mortem]

- **Backups.**
  - The database is backed up daily, encrypted, and stored outside both the server and the hosting account.
  - Rikke and Valdemar are both alerted if there has been no successful backup for 24 hours.
  - A backup is taken right before every update to the site.
  - Restoring a backup is rehearsed before invitations, after any server change and right after the RSVP deadline. A rehearsal passes only if a known guest link opens the right household with its answers.
  - Backups are kept for at most 30 days, so deleted allergy information disappears from them too.
- **Monitoring.** An outside check alerts both Rikke and Valdemar on their phones within 15 minutes if the site is down. They are also warned three weeks before the domain, the certificate or the hosting expires.
- **Access.** Both Rikke and Valdemar can log in to the domain, the hosting, the backups and the server, even if a laptop is lost. A one-page guide says what to do if the site goes down.
- **Updates.** An update goes out only after all tests pass. A backup is taken first, and a check afterwards confirms that a real guest link still opens the right household and that the admin counts are unchanged. There are no updates in the last two weeks before the deadline, except fixes for a broken guest flow.

**Going live**

- **Device floor.** A few older guests are asked which phones and tablets they use. The invitation and the whole RSVP must work on those devices, including inside Messenger's and Facebook's built-in browsers. This is checked on a real old device. The invitation text and the RSVP button appear even if the animation or scripts fail.
- **Pilot.** Guests are told in advance, through a channel they trust, that a personal link is coming from Rikke or Valdemar. Then three to five friendly households, including the oldest guest and someone with an old device, get their invitations first. Each completes a full RSVP, and reports "I have paid". At least one Vipps payment and one bank payment use exactly the details shown. The couple checks the counts, and writes down a go or no-go before the rest are sent in batches.

**Privacy in operation**

- A short record of what personal data is processed, why, and where it is stored.
- A plan for a data leak: who does what, and reporting to Datatilsynet within 72 hours when required.
- The privacy page lists the companies that process data for the couple (hosting).
- Guest pages load nothing, such as fonts or scripts, from other companies, so guests' visits are not shared with them.

### 3.3 If time and capacity allow

These are built only if they can be finished before the ready date (1 November 2027). Otherwise they are not built before the wedding.

- **Envelope animation.** A green envelope opens into the invitation the first time a guest visits. It can be skipped and respects the phone's "reduce motion" setting. *(Built 2026-12-11, [spec](../../../implementation-artifacts/spec-konvolutt-apning.md), at Rikke's request («kjør på med konvolutten»): on the first visit on a device the guest taps the envelope to open it; a second tap skips to the end; it never shows under reduced motion, without JavaScript or without storage. Part C, the envelope as the link preview, was built 2026-12-13 ([spec](../../../implementation-artifacts/spec-konvolutt-forhandsvisning.md)); Rikke confirmed it in SMS and Messenger on 2026-12-14.)*
- **Vipps QR code.** Shown next to the Vipps number.
- **Print page.** A printer-friendly page with the numbers Hardingasete needs.
- **Speech sign-up.** Speech sign-ups that reach the toastmaster.
- **Gift list.** A simple text page, possibly with links, for example to an external wish list.
- **English.** An English version with a language button.
- **PC layout.** A layout that uses the larger screen on a PC.

### 3.4 Out of scope

- **Payment through the site.** Online payment, and Vipps payment requests sent to guests; guests pay the couple by Vipps or bank transfer.
- **Payment confirmation to guests.** Guests see what they reported paying, not the couple's registrations.
- **Sending.** The site sending invitations or reminders; the couple does this by hand.
- **Sending to Hardingasete.** The site sending numbers to Hardingasete; the couple emails them.
- **Guest logins.** Guest accounts and passwords; the link is the login.
- **AI.** AI features in the site; they would add cost, and the course does not require them.
- **Activity sign-up.** Sign-up for the rebus, sauna and hot tub, or yoga; these are information only (Q6).
- **Cabin allocation.** Deciding who sleeps in which cabin; the couple does this outside the site.
- **Payment code.** A numeric household code in the payment message (D8); the message uses the household's names instead (FR-71).
- **Answering for oneself only.** The respondent answers for everyone in the household; there is no "answers for themselves" choice.
- **Lost links.** Self-service link recovery; the couple resends links by hand.
- **Change emails.** Email to the couple when a guest changes an answer.
- **Questions through the site.** An "Ask us" form; guests call or message the couple, whose phone numbers are at the bottom of every guest page (removed 2026-11-15).
- **Change notices to guests.** The site sending email or SMS to guests when information changes; the couple sends a message themselves if something important changes.
- **Grace period.** A grace period after the deadline (D5).
- **Guest list for guests.** A "who's coming" list that guests can see; it would show guests who else is coming.
- **Children.** Children and child prices; the wedding is child-free.
- **Diagnoses.** Diagnoses in allergy information.
- **Hosting for the course.** Hosting for the course delivery.

## 4. User journeys

Apart from Rikke and Valdemar, all people in these journeys are fictional. The guests among them are reused as test data (FR-68).

### UJ-1: Bestefar Sigmund answers for himself and bestemor

**Sigmund, 78**, is not used to technology. He gets a text message with a link and opens it on his phone.

1. **First impression.** He sees an invitation: Rikke and Valdemar are getting married on Saturday 27 May 2028 at Hardingasete, and **he and bestemor** are invited. The RSVP deadline and "Svar" in the menu and in the deadline line are visible without scrolling; "Svar" takes him down to the RSVP button, past the information and the child-free note. *(If time: a green envelope sealed with "R & V" opens and unfolds into the invitation the first time he visits.)* *(Built 2026-12-11: he taps the envelope and it opens into the invitation.)*
2. **He scrolls.** Below the invitation he finds three short entries: the programme, practical information (including the venue and the area), and one about the couple. Each opens its own page through "Read more", so the RSVP button never gets lost. The button is repeated at the bottom.
3. **He starts his answer.** The form already shows "I am Sigmund", because it is his link. He could change it if bestemor were using his phone.
   - First he marks who is coming: both of them.
   - Then he answers that both are there the whole weekend, Friday to Sunday.
   - Next come the meals and whether they stay overnight. Prices are shown before he chooses.
   - Where he needs more context, for example about the cabins at Hardingasete and what they cost, a "Read more" box opens inside the step, so he never leaves the form.
   - If he tries to leave before sending, the site tells him his answer is not sent yet.
4. **Allergies (optional).** He chooses "No allergies or dietary needs" for himself. He fills in bestemor's dietary needs, says yes to the consent, and confirms that she knows about it and agrees.
5. **Check before sending.** The page says at the top that the answer is not sent yet. He sees all answers and the household total, changes anything that is wrong, and presses **"Send answer"**.
6. **Thank you.** He gets a clear confirmation that matches the answer:
   - Coming: "Thank you for taking the time to answer – we look forward to celebrating the big day with you!"
   - Not coming: "We're sorry you can't make it, but we completely understand."
7. **Payment.** He chooses to pay now or later.
   - **Now:** he sees the amount, the Vipps number (and a QR code, if time), the account number and the household's own payment message: "Bryllup" followed by both their names. After paying, he taps "I have paid", checks the amount and that he used Vipps, and then sees what he reported and when.
   - **Later:** he is told that the same link always shows what he owes and how to pay.
8. **Done.** The page now says: "You can now safely close the invitation."

**Done when:** Sigmund knows the answer is sent, knows what he owes, and knows the link will always show his answer again.
**Biggest risk:** too much happening at once and too many things asking for his attention. Every screen must have one obvious next step.

### UJ-2: Onkel Arild answers for a household where not everyone comes

**Arild** answers for himself, **tante Marie**, **Filippa** and **Leone**. Both daughters are adults who still live at home.

1. **One answer for everyone.** He opens his own link, and the form shows "I am Arild".
   - First he marks who is coming: Arild, Marie and Filippa are coming, and Leone is not. Nothing is ticked in advance.
   - Asked whether everyone who is coming is there the whole weekend, he answers "No", and chooses Saturday and Sunday for Filippa.
2. **The form adapts.**
   - It asks nothing more about Leone.
   - Filippa is only offered the meals on the days she is there. Saturday breakfast is only offered to those who arrive on Friday, and Saturday lunch and dinner are on the couple, so they are not asked about.
   - At the accommodation step, the form says clearly that a cabin is booked for the whole weekend: Filippa can sleep there one night, but pays for both.
   - The total matches exactly what was chosen.
3. **He checks, sends and pays**, as in UJ-1.
4. **A change of plans.** Two weeks later, before the deadline, the RSVP button has become **"See or change answer"**. The top of the form shows what was answered, by whom and when. He changes the answer.
   - If the total goes up, he sees what remains to pay.
   - If it goes down, he is told the couple has been notified and will refund the difference.
5. **Marie opens her own link.** She sees that Arild has already answered and when, instead of an empty form. If she had opened the form before Arild sent his answer, the site would have shown her his answer before she could send hers. No answer is overwritten without anyone seeing it.
6. **After the deadline** the form is locked, and the page tells them to contact the couple directly.

**The couple** sees the household marked "Changed" in the overview. *(2027: they can also open a full history of who changed what and when.)* When they have paid Arild back, they register the refund, and the household's balance is zero again.

### UJ-3: Synne has lost her link and needs a change after the deadline

**Synne** is a friend. She got a new phone, and the message with her link is gone.

1. **She sends a message** to Rikke or Valdemar.
2. **Rikke finds Synne in the admin area on her own phone**, copies Synne's link and sends it again.
3. **If a link has gone astray**, for example forwarded to the wrong person, Rikke deactivates it and creates a new one. Only that guest's link changes; the rest of the household keeps theirs. The old link only says that this is a private invitation and that the visitor should contact the couple the way they usually do. It shows no names, phone numbers or answers.
4. **After the deadline** the button only says **"See answer"**. Synne can see her household's answers but not change them, and she is told the deadline has passed and how to reach Rikke and Valdemar. She can still see how to pay, tap "I have paid", read the information pages, ask the couple a question and withdraw her allergy consent.
5. **Rikke fills in or changes the answer for her** from the admin area, in the same form the guests use. If Synne mentions an allergy on the phone, Rikke sends her the consent text by message and registers the consent when Synne replies yes. The site records who registered it, how, and when.
6. **If something goes wrong**, such as an error message or a page that won't load, Synne still sees how to reach the couple. Their phone numbers are on every guest page.

### UJ-4: Rikke checks the numbers and sends them to Hardingasete

The RSVP deadline has passed, and Hardingasete needs the final numbers soon.

1. **Rikke logs in** and first sees **"Needs attention"** (FR-56) at the very top, without scrolling: a clear list of what Rikke or Valdemar must handle. It shows:
   - households that haven't answered;
   - guests who haven't answered the allergy question;
   - "I have paid" reports that don't match a registered payment;
   - refunds owed;
   - households that have changed their answer.

   She marks each item as handled or seen, and it leaves the list. *(2027: it also lists guests whose invitation isn't marked as sent, and households that haven't started a few weeks after it was sent, FR-77.)* When nothing needs attention, it says so. *Changed 2026-11-11 in the UX work: Rikke wants to see at once if something needs following up.*
2. **Right below is how many have answered** ("Answered: 28 of 30 households") with a link to what everyone answered (FR-57), and then the **summary** (FR-54) in small separate groups:
   - how many people and households are coming, not coming, or haven't answered
   - how many come the whole weekend and how many don't, and which days those come
   - who does *not* stay overnight, and the number of beds
   - the count per meal and per allergy category, and how many coming guests haven't answered the allergy question
   - how many households have paid, part paid, not paid, have nothing to pay, or are owed a refund
   - who comes on Thursday, with the names
3. **She trusts the numbers** because every count opens the people behind it. When she taps "12 for Friday dinner", she sees who the 12 are. She can also open the full overview of every household, person and answer, and count for herself.
4. **"Not answered" is clear**, with names and contact details. Rikke contacts them herself. *(2027: she adds a dated note to the household, for example "Contacted 12.01".)*
5. **She types the numbers into an email to Hardingasete**: meals, guests, beds, and allergies with names and counts. *(If time: a printer-friendly page with exactly what Hardingasete needs.)* Outside the site, the couple decides who sleeps in which cabin.

**The helpers** (toastmaster, maid of honour, best man) log in and see the same overview, but cannot change anything.

### UJ-5: Rikke follows up payments

Some Vipps payments and bank transfers have come in.

1. **Rikke checks Vipps and her online bank.** Each household's own payment message makes it easy to see who paid. On the site, she registers each amount received, for example "Received 900 kr".
2. **The site works out each household's status** from the amounts: nothing to pay, not paid, part paid (X missing), paid, or refund owed (X). Only the couple and the helpers see this status.
3. **If a guest has reported "I have paid", but the amount registered as received is lower**, the household is **marked red** in the overview and listed under "Needs attention".
4. **Rikke sends reminders herself** by message. *(2027: she adds a dated note that the household has been contacted, shown in both the not-answered list and the payment overview.)*

### UJ-6: Ingrid, the examiner, runs the app

**Ingrid** grades IBE160. She doesn't know the project and uses an ordinary PC.

1. **She clones the repo and reads the README.** It says what the app does and which tools and versions she needs, with commands she can copy.
2. **She installs and starts the app** with a few commands. She needs none of Rikke's accounts or keys; the example settings file (`.env.example`) works as it is.
3. **She fills the database with fictional guests.** They are the people from these journeys, plus households that cover the rest of the expected-results list. The README lists a test link per guest and logins for a test admin and a test helper. These exist only in the test data.
4. **She opens a guest link** in a narrow window, like a phone, and goes through the whole RSVP flow. She tries wrong input and checks the receipt.
5. **She logs in as admin** and sees that the summary matches the expected-results list in the documentation.
6. **She tests the deadline** by moving it to yesterday in the admin settings. The guest can no longer change the answer; the admin still can.
7. **She runs the tests with one command.** Among other things, they check that the admin counts match the expected-results list.

**Done when:** Ingrid has run the app and the tests within 15–20 minutes without asking Rikke anything.

## 5. Functional requirements

### 5.1 Personal links and access

- **FR-1** Each guest has their own personal link with a long random code that cannot be guessed. The link is the guest's only login; guests have no accounts or passwords. [brief, UJ-1]
- **FR-2** A link opens the guest's household and nothing else: the invitation, the household's answers, its total and its payment information. [brief]
- **FR-3** Opening a link never changes anything. Only a deliberate action by the guest, such as pressing a button, saves data. This matters because chat apps and email scanners open links by themselves. [C4, R 4.1]
- **FR-4** Page titles and link previews are the same for everyone and contain no names. [C7]
- **FR-5** Without a valid link, the site shows only a friendly message: this is a private invitation, and the visitor should contact the couple the way they usually do. This covers an unknown or deactivated link and the site's address without a link code. The message shows no names, phone numbers, date or place. [UJ-3]
- **FR-6** With a valid link, the couple's contact details are on every guest page, including error messages. The one exception is the 400 page (a request the site cannot trust, for example an unknown host), which is always impersonal and asks the guest to contact the couple directly. *(Changed 2026-11-23 after the Epic 1 retrospective (R2), approved by Rikke: Story 1.8 built the 400 page without contact details because it cannot trust the address it was reached on; see AD-15.)* [UJ-3]

### 5.2 Invitation and information pages

- **FR-7** The front page looks like an invitation. Without scrolling on a phone, it shows the couple's names, the date and place, the names of the invited household and the RSVP deadline, and "Svar" is visible in two places: as a button in the menu at the top, which stays visible while scrolling on a screen at least 400px tall and 20em wide, and as a link in the deadline line. Both take the guest straight down to the RSVP button, which comes after the information about the wedding together with the note that the weekend is child-free. On the first screen the deadline may be the date alone; the weekday and time stand next to the RSVP button (FR-41). *Changed 2026-11-23 after the Epic 1 retrospective (R1), approved by Rikke: Story 1.5 keeps the menu sticky only on a screen at least 400px tall and 20em wide, because on a narrower or lower screen the wrapped menu would cover what a link jumps to (DESIGN.md › Nav bar).* *Changed 2026-11-11 in the UX work: the couple wants guests to see that the invitation has more content than the first screen, and "Svar" in two places keeps the way to answer obvious.* [UJ-1, review, UX memlog]
- **FR-8** Below the invitation is a short section with one entry each for Programme, Practical information and Our story (*Vår historie*, called About us until 2026-11-15): a picture, one line of text and "Read more", which opens the topic's own page. After the section comes the RSVP panel with the child-free note, the deadline and the RSVP button (FR-7). [UJ-1]
- **FR-9** The programme shows the weekend day by day, including when the cabins are ready and when they must be empty, marks what costs money and says what to bring. Everyone sees every activity. The page says that everything in the programme is voluntary. The sauna and hot tub, and yoga are information only, with no sign-up. Above Friday, a closed sheet «For dem som ønsker å komme tidligere» says that Thursday 25 May is a public holiday, that the couple does not expect anyone to come early, that they can help find somewhere to stay from Thursday to Friday, and that everyone who wants to is welcome on a hike on Friday morning. The hike is in this closed sheet on purpose: it is for those who come early, so it does not stand in the programme as something guests are expected to join (Rikke, 2026-12-09; grammar corrected at her request, 2026-12-14). *(Changed 2026-12-09, round five, part 1: the hike and rebus left the programme and the hike moved to the early-arrival sheet. At that point, whether the RSVP form still asked about the hike was left to part 2; part 2b below later removed the question and count.)* [Q6, brief]
- **FR-10** The practical information covers the ceremony in Strandebarm kirke at 14.00, its address (labelled «Adresse») and directions, the approximate 15-minute drive from Hardingasete, transport and parking, the venue (Hardingasete, the farmyard and the cabins) and the area around it, dress codes, house rules (child-free, little phone use) and what to bring. The guest-facing ceremony details omit the approximate kilometre distance. *(Changed 2026-11-23 after the Epic 1 retrospective (R3), approved by Rikke: the button that opens the directions in a map service is built in Story 7.4, not Story 1.6, because the address and the map service are not decided yet. Updated 2026-12-14 with Rikke's confirmed church/address facts and presentation choice.)* [brief]
- **FR-11** Every information page has an obvious way back to the invitation. [UJ-1]

### 5.3 RSVP form

- **FR-12** The form shows "I am [name]", already set to the link's owner. The respondent can switch to another member of the household. The choice records who answered. [C6, UJ-1]
- **FR-13** The form goes step by step, with one clear task per step, a visible Back link and a sign of how far the respondent has come. FR-14 sets the first two steps, and the UX phase sets the order of the rest. [D9]
- **FR-14** The first step asks who in the household is coming: each person is marked "Coming" or "Not coming", and nothing is chosen in advance. The next step asks which days they come, with three choices: everyone the whole wedding weekend, Friday to Sunday; everyone the whole weekend and coming earlier, Thursday to Sunday; or the days chosen for each person. Choosing days per person shows a box for Thursday, Friday, Saturday and Sunday for each person at once (with JavaScript; without it, «Fortsett» shows them). Friday and Sunday without Saturday is not possible. Thursday is free: it can be chosen with any days, or alone, but has no price, no cabin booking and does not change what "the whole weekend" means for the cabin and the meals. [UJ-2, D1, review, Rikke 2026-11-16, Rikke 2026-12-09]
- **FR-15** Later steps only ask about people who are coming, and only for the days they are there. A meal is offered only on days the person is present, and Saturday breakfast only to those present on both Friday and Saturday. [UJ-2]
- **FR-16** For each person who is coming, the respondent answers yes or no to staying overnight. The form states clearly that a cabin is booked for the whole weekend and that both nights are paid, even if the guest sleeps there only one night. *Changed 2026-12-09, round five 2a (Rikke): the question is «Skal du/dere bo på Hardingasete?», the form says the rooms are booked («Rommene bookes») for the whole weekend, and a button opens Praktisk's «Hardingasete og hyttene» as a pop-up.* [D1, UJ-2]
- **FR-17** ~~Each person present on Friday is asked about the Friday mountain hike: yes, no or maybe. Others are not asked.~~ **Removed 2026-12-09** (round five 2b, Rikke): the hike is only told about in the programme's sheet for those who come early (FR-9), so the form, the summaries and the admin no longer ask about or count it. [brief]
- **FR-18** ~~Expected arrival is optional and asked per person who is coming, with fixed choices including "Don't know". There are no time pickers.~~ **Removed 2026-11-11** in the UX work: the days each guest chooses (FR-14) already tell the couple when they arrive, so a separate arrival question adds a step without new information. [D11, UX memlog]
- **FR-19** "Read more" inside a step (the programme on the days step, Hardingasete and the cabins on the overnight step, the privacy text on the allergy step) opens as a pop-up over the step that the respondent closes again, so the respondent never leaves the form. Without JavaScript it opens the page in a new tab (the privacy button saves the step and opens the privacy page). [UJ-1] *(Changed 2026-12-09, round five 2a, Rikke: pop-ups instead of opening in place.)*
- **FR-20** Leaving the form before sending shows a warning that the answer is not sent yet. [UJ-1]
- **FR-21** Before sending, a check page says at the top that the answer is not sent yet. It shows every answer per person and the household total, with a "Change" link for each part. Optional questions that were skipped show as "Not provided". The button says "Send answer". [D9, R 1.7, review]
- **FR-22** Errors appear next to the field, with a hint on how to fix them. After a failed attempt to continue, a summary at the top lists each error and links to its field. [R 3.5]
- **FR-23** After sending, a receipt confirms the answer with a message that fits it: one for those who are coming and one for those who can't. "You can now safely close the invitation" appears after the payment choice (FR-34), or straight away when there is nothing to pay. [UJ-1, review]
- **FR-24** Once the household has answered, the invitation shows the household's status: the top of the invitation says when the answer was sent, with a link down to the status, and the status stands where the RSVP button was: that the answer is sent (by whom and when), the total, what has been reported paid, and the deadline. "See or change answer" (FR-37) opens the answers. *Changed 2026-11-15 in the UX work: the status took the RSVP section's place instead of standing near the top.* [D9, UJ-2, review, UX memlog]
- **FR-70** Each day is shown with its date and what happens that day. The form stops answers that contradict each other, such as staying overnight while being present only one day, or Friday and Sunday without Saturday (FR-14), and explains why. [review]
- **FR-78** An unsent answer is kept on the guest's own device if they leave or switch apps, or if the page reloads, and it is offered back when they return through their link. [review, UX memlog] *Moved from [2027] to tier 1 on 2026-11-11: the usability test with older guests is exactly where an interrupted answer would be lost.*

### 5.4 Allergies and consent

- **FR-25** For each person who is coming, the respondent either enters allergies and dietary needs or chooses "No allergies or dietary needs". Allergies use fixed categories (gluten, lactose, nuts, shellfish, vegetarian, vegan, other) and a short note. No diagnoses. The question is optional. [D10, C2, review]
- **FR-26** Allergy information is saved only if the respondent gives consent through a separate Yes/No choice that starts unanswered ("I consent to …"). This includes the choice "No allergies or dietary needs". *Changed 2026-11-16 in the architecture: Rikke wanted it stored without consent only if that meets the privacy rules, and the EU court reads health data broadly, so consent covers it too.* The consent text says: [C1, UJ-4, architecture AD-18]
  - what the information is for;
  - who can see it: the couple, toastmaster, maid of honour and best man;
  - that names and allergies are passed on to Hardingasete's kitchen;
  - that consent can be withdrawn through the same link.

  *Changed 2026-12-09, round five 2a (Rikke: «det nå er for mye tekst. Mye av dette holder at står under "Personvern"»): the step itself says what the information is for, that consent is asked for each person and that it can be withdrawn at any time. Who can see it and that the kitchen gets it are in the privacy text, which the button «Les mer om personvern» right under the consent text opens as a pop-up before any Yes/No (without JavaScript it opens the privacy page and keeps the step). The consent text version is 2026-12-09 (FR-29).*
- **FR-27** When the respondent enters allergies for others, they confirm that those people know about it and agree. [C2]
- **FR-28** The RSVP can always be sent without consent. If allergies are entered but consent is not given, the form says plainly, before sending, that the allergy information will not be saved and that the guest can tell the couple directly. [C1, review]
- **FR-29** Consent is stored per person: when it was given, who gave it (the person, another household member or the couple) and which version of the consent text was shown. [C1, review]
- **FR-30** Consent can be withdrawn through the personal link at any time, also after the deadline. Withdrawing deletes that person's allergy information and marks the household "Changed". [C1, UJ-3, GDPR Art. 7(3)]
- **FR-31** Before the couple registers allergies for a guest, they send the guest the consent text by message, and they register the consent only when the guest replies yes. The site records who registered it, the channel, the text version and when. [UJ-3, review]

### 5.5 Prices, total and payment for guests

- **FR-32** The price of each paid option is shown before the guest chooses. The paid options are the cabin for the whole weekend, Friday dinner, Saturday breakfast and Sunday breakfast. A short, friendly note explains why guests pay: these are Hardingasete's prices, and the couple pays for Saturday lunch and dinner. *Changed 2026-12-09, round five 2a (Rikke: «Stryk hele denne», «Bare overnatting»): the note is on the meals step only; the overnight step shows the price as «Pris for overnatting hele helgen».* A price of 0 means the couple covers the item: it is offered without a price, the programme says «… dekker vi», and a step where every price is 0 says the couple covers it instead (Rikke 2026-11-21, DW-14/DW-43, 2026-12-03). [C3]
- **FR-33** The household total is visible along the way and is the same on the check page and the receipt. It is always calculated from the answers and the current prices, never typed in. [C3, D6]
- **FR-34** After sending, a household with something to pay chooses "Pay now" or "Pay later". [UJ-1, D8]
  - **Pay now** shows the amount, the Vipps number, the bank account number and the household's payment message (FR-71).
  - **Pay later** explains that the link always shows what is owed and how to pay.
- **FR-35** The guest can report "I have paid", with the amount (pre-filled with what is owed), the method (Vipps or bank) and, if someone else paid, who. Afterwards the guest sees what they reported and when, and can correct it. An amount above 10 000 000 kr, which is above any total a household can reach with the FR-64 price bound, is refused with a field error (Story 5.1 follow-up, 2026-12-03). [UJ-1, UJ-5, review]
- **FR-36** If the total changes after the guest has reported paying, the guest sees what remains to pay, or that the couple has been told and will refund the difference. [UJ-2]
- **FR-71** Each household has its own payment message: "Bryllup" followed by the household's names. The couple can adjust it, and the site warns if two households would get the same message. [review]

### 5.6 Changing an answer, deadline and lock

- **FR-37** Before the deadline, once the household has answered, the RSVP button becomes "See or change answer" and opens the form with the answers filled in. [UJ-2]
- **FR-38** Before anyone edits, the form shows who last updated the answer and when. If someone else in the household sends an answer after the respondent opened the form, the site shows that answer (who, when and what differs) before the respondent can send. No answer is overwritten without anyone seeing it. [C5 changed, UJ-2, review]
- **FR-39** A household is marked "Changed" when a guest or the couple changes a sent answer, or when allergy consent is withdrawn. The first answer and "I have paid" reports don't count as changes. [UJ-2, review]
- **FR-40** The full history of each household's changes (who changed what, and when) is kept. For allergies, it records only that the information changed, never the content. [UJ-2, review] **[2027]**
- **FR-41** The RSVP deadline is a date: guests can answer until 23:59 Norwegian time that day. It is shown with weekday, date and time next to the RSVP button and in the household's status. All times on the site are Norwegian time. [D4, review]
- **FR-42** After the deadline, guests can no longer change who is coming, days, meals, overnight stay or allergies. [D5, UJ-3]
  - The button says "See answer". The page explains that the deadline has passed and shows how to reach Rikke and Valdemar.
  - Payment information, "I have paid", the information pages and consent withdrawal still work.
  - Households that never answered see the same message.

### 5.7 Questions to the couple

**Removed 2026-11-15** in the UX work: Rikke chose to drop the "Ask us" link. Guests ask by phone or message instead, with the couple's numbers at the bottom of every guest page. The site then stores no free-text questions and needs no email provider.

- **FR-43** ~~An "Ask us" button on every guest page lets the guest send a short question. The form says that Rikke, Valdemar and the helpers can read it, and asks guests not to write health information there.~~ **Removed.**
- **FR-44** ~~Questions are always stored and listed under "Needs attention". The couple answers outside the site and marks the question as answered.~~ **Removed.**
- **FR-45** ~~If an email key is configured, each question is also emailed to the couple. Otherwise it is written to the terminal.~~ **Removed.**

### 5.8 Admin access and roles

- **FR-46** Admin users log in with a username and password. There are two roles: the **couple**, with full access, and **helpers**, who see everything and change nothing. [UJ-4]
- **FR-47** Rikke creates the admin accounts for the couple and the helpers with a command. There is no self-registration.
- **FR-48** Quick tasks work well on a phone: finding a guest, copying their link and seeing whether they have answered. The full overview also works on a phone, but may be designed for a PC. [UJ-3]

### 5.9 Guest list and links

- **FR-49** The couple adds, edits and removes households and guests one by one. Each guest has a name and, optionally, a phone number and an email address, which the couple enters. *Added 2026-12-04 ([DW-33](../../../implementation-artifacts/spec-6-4-same-name-in-one-household.md)): two people in one household need names that can be told apart, because the RSVP form names each person.* [brief]
- **FR-50** The couple can move a guest to another household. *Added 2026-12-04 ([DW-111](../../../implementation-artifacts/spec-8-1-move-refuses-same-name.md)): not into a household where someone's name reads the same as the guest's (the FR-49 rule).* [brief]
- **FR-51** The couple can search for a guest by name, copy the guest's link and see their contact details. [UJ-3]
- **FR-52** For each guest, the couple can copy a warm, ready-to-send invitation message with the guest's name and link, so the right link goes to the right person. **[2027]**
- **FR-53** The couple can deactivate a guest's link and create a new one. Only that guest's link changes. [UJ-3]
- **FR-76** For each guest, the couple records that the invitation was sent, with the date and the channel (SMS, Messenger or email). Each resend is recorded with a reason, so SM-6 can be counted. [review] **[2027]**

### 5.10 Overview and "Needs attention"

- **FR-54** Below "Needs attention" (FR-56), the admin home page shows how many households have answered out of all, with a link to the full overview (FR-57), and then a summary in small separate groups: [UJ-4, UX memlog]
  - people and households who are coming, not coming, or haven't answered (FR-74);
  - how many come the whole weekend and how many don't, broken down by which days they come;
  - who does not stay overnight, and the number of beds;
  - the count per meal (FR-73) and per allergy category;
  - how many guests who are coming haven't answered the allergy question;
  - the number of households in each payment status (FR-60);
  - who comes on Thursday, with the count and the names (round five 2b, 2026-12-09; it replaced the hike interest).
- **FR-55** Every count opens a list of the people behind it. [UJ-4]
- **FR-56** At the very top of the admin home page, visible without scrolling, "Needs attention" lists (and says so when the list is empty): [UJ-4, UJ-5, UX memlog]
  - households that haven't answered;
  - guests who are coming but have nothing registered for allergies, neither allergies nor "No allergies or dietary needs";
  - "I have paid" reports without a matching payment (FR-61), in red;
  - refunds owed;
  - households marked "Changed".

  Each item can be marked as handled or seen, and then leaves the list.
- **FR-57** A full overview lists every household with who comes, the total and the payment status; households that haven't answered come first and stand out. Each household has its own page with every person's answers, contact details and notes. On a phone, a guest's phone number and email can be tapped to call or write. *Changed 2026-11-15 in the UX work: the overview and the guest list (FR-49) became one page, with the details on each household's page.* [UJ-4, UX memlog]
- **FR-58** An allergy list shows names and categories for everyone who consented, ready to pass on to Hardingasete. [UJ-4]
- **FR-77** The site records when a household has started: pressed Start or saved an answer, never just loaded the page. "Needs attention" also lists guests whose invitation is not yet marked as sent (FR-76), and households that haven't started a few weeks after their invitation was sent. The exact number of weeks is set in the UX phase. [C4, review] **[2027]**

### 5.11 Payments

- **FR-59** The couple registers the amounts received from each household and the refunds paid back. A registration can be corrected or undone. [UJ-5]
- **FR-60** The site works out each household's payment status by comparing the amount received, minus refunds, with the total: [UJ-5, review]
  - **nothing to pay:** the total is 0 kr and nothing has been received;
  - **not paid:** nothing has been received;
  - **part paid:** less than the total has been received, and the status shows the amount still missing;
  - **paid:** the total has been received;
  - **refund owed:** more than the total has been received, and the status shows the amount to refund.

  A household that hasn't answered has no payment status and shows as "Not answered". *(Changed 2026-11-16 in Story 1.3: Rikke decided this while checking the expected-results list, because "nothing to pay" looked wrong for a household that has not answered yet.)*

  Only the couple and the helpers see these statuses.
- **FR-61** An "I have paid" report matches when the amount registered as received, minus refunds, is at least the amount the guest reported. A household whose report doesn't match is marked red in the overview and listed under "Needs attention". [UJ-5, review]
- **FR-62** Each household has one dated contact note, for example "Contacted 12.01: payment reminder". It shows both in the not-answered list and in the payment overview. [UJ-4, UJ-5] **[2027]**

### 5.12 Overrides and settings

- **FR-63** The couple can fill in or change any household's answer, also after the deadline, using the same form as the guests. Such changes record the admin as the author. [UJ-3, D5, review]
- **FR-64** In the admin area, the couple can change the prices, the RSVP deadline, their contact details and the payment details (Vipps number and account number). Helpers cannot. When the deadline is changed, the site repeats the new deadline in words and asks for confirmation. A deadline in the past or within two weeks also shows how many households would be locked out. A price above 100 000 kr and a phone number that cannot be dialled are refused with a field error (Story 4.5 follow-up, 2026-12-03). [UJ-6, review]
- **FR-65** Changing prices after households have answered shows a warning with the number of households whose total will change. [UJ-6]

The text on the information pages lives in the code in v1, so changing it means changing the code (D12).

### 5.13 Privacy functions

- **FR-66** A privacy page explains: [R 3.3, review]
  - what is collected and why, including the phone numbers and email addresses the couple enters;
  - who is responsible: Rikke and Valdemar together;
  - the legal basis for each kind of information (NFR-3);
  - who can see it: the couple and the helpers, and for allergies also Hardingasete's kitchen;
  - when it is deleted;
  - the guest's rights, including withdrawing consent and complaining to Datatilsynet;
  - how to contact the couple.

  It is linked from the bottom of every page and from the consent question.
- **FR-67** The couple can delete all guest data in one operation, after a clear confirmation. This covers answers, contact details, consent records, the change history, notes and payments. [review] **[2027]**

### 5.14 Local setup and test data (course version)

- **FR-68** One documented command, separate from starting the app, fills the database with fictional test data: [UJ-6, review]
  - the people from UJ-1 to UJ-3;
  - households that cover the expected-results list:
    - one that declines entirely (nothing to pay);
    - a guest who comes only on Saturday, without a cabin;
    - one that has paid;
    - one that has part paid;
    - one that is owed a refund;
    - one with an "I have paid" report and no matching payment;
    - one that hasn't answered;
    - a guest with an allergy and consent;
    - a guest who entered an allergy but didn't consent;
    - a guest who withdrew consent;
  - fictional contact details and a test link for each guest;
  - fictional prices, a deadline and contact details for the couple, plus obviously invalid payment details;
  - a test couple admin and a test helper.
- **FR-69** An expected-results list is worked out by hand for the test data before the code it checks is written, and is committed to the repository. It covers counts, totals, payment statuses and the deadline lock, and the automated tests check it. [UJ-6, brief, review]
- **FR-72** Test data never reaches the real site. The command that fills in test data refuses to run against a production site, and test accounts and test links exist only in the test data. [review]

### 5.15 Rules for counts and totals

- **FR-73** **Meals.** Guests choose the paid meals: Friday dinner, Saturday breakfast and Sunday breakfast (FR-15). Saturday lunch and dinner are paid by the couple and are not asked about; everyone present on Saturday is counted for both. Meals do not depend on staying overnight. [D2, brief, review]
- **FR-74** **People and households.** Each person is coming, not coming, or hasn't answered. A household counts as answered once an answer has been sent, and as coming when at least one person in it is coming. [brief, review]
- **FR-75** **Removed choices.** When a person is changed to not coming, or a day is removed, the choices for that person or day are removed too, so they never count in totals or numbers. [review]

## 6. Non-functional requirements

### NFR-1 Reliability (Rikke's top priority)

- A guest's link keeps working from the day it is sent until the data is deleted. The domain and the link format are fixed before invitations go out and never change afterwards.
- Links work when sent by SMS, Messenger and email: they are short enough and use only characters that are safe in links. Before invitations go out, a test link is sent through all three channels and opened on both Android and iPhone.
- Saving either succeeds and says so, or fails with a clear message and keeps what the guest entered. Nothing is lost without the guest knowing.
- In production, the site is available from the invitations until the wedding, with no planned downtime in the last two weeks before the deadline.
- In production, the backups, monitoring, access, update rules and pilot in section 3.2 apply.

### NFR-2 Correct numbers

- All counts, totals and payment statuses are calculated from the stored answers and payments, never stored separately. The rules in section 5.15 decide every count. [D6]
- Amounts are whole kroner.
- Automated tests check that the admin counts and totals match the expected-results list (FR-69).

### NFR-3 Privacy

- GDPR is assumed to apply, and allergies are treated as health data. [R 3.1, R 3.2]
- Rikke and Valdemar are jointly responsible for the data (joint controllers).
- The legal basis for each kind of information is the couple's own assessment, not legal advice: [review]

  | Information | Purpose | Legal basis | Who sees it |
  |---|---|---|---|
  | Names, households and links | Inviting guests and collecting answers | Legitimate interest | The couple and helpers |
  | Phone numbers and email addresses entered by the couple | Following up guests | Legitimate interest | The couple and helpers |
  | Answers: attendance, days, meals, overnight stay | Planning the weekend and giving numbers to Hardingasete | Legitimate interest | The couple and helpers; numbers go to Hardingasete |
  | Allergies and dietary needs, including "No allergies or dietary needs" | Safe food from Hardingasete's kitchen | Explicit consent (GDPR Art. 9(2)(a)) | The couple and helpers; names and allergies go to Hardingasete's kitchen |
  | Consent records | Showing that consent was given | Legal obligation to prove consent (Art. 7(1)) | The couple |
  | Payments and "I have paid" reports | Keeping track of money | Legitimate interest | The couple and helpers |

- Only what is needed is collected. Guests are stored with a name and, optionally, a phone number and email so the couple can follow up. Allergies are categories and a short note, with no diagnoses.
- The repository is public. Only fictional data is used in the repository, tests, test data, screenshots, the usability test and AI tools. Apart from Rikke and Valdemar, all people named in this PRD are fictional.
- Real data lives only in the production database, hosted in the EU/EEA. The hosting provider has a data processing agreement.
- Real data is deleted by 31 August 2028. That includes emailed copies, such as the allergy list sent to Hardingasete.
- **Accepted risk.** When one adult enters allergies for another, the consent comes from the respondent's confirmation, not from the person themselves (C2). This risk was accepted on 2026-11-06. FR-29 records who gave each consent.

### NFR-4 Security

- Link codes have at least 128 bits of randomness and contain no personal data. [R 4.1]
- Guest pages are hidden from search engines and do not pass the link on to other sites. Repeated attempts with wrong links are slowed down. [R 4.1]
- Admin passwords are stored with a modern password-hashing method. [R 4.2]
- Admin sessions expire after a period of inactivity. [R 4.2]
- Forms are protected against forged submissions. [R 4.2]
- Repeated login attempts are slowed down. [R 4.2]
- Apart from a household's own answers, which its links show (FR-2), only logged-in admins see guest answers. The server, not just the page, stops helpers from changing data.
- No secrets in the repository. Real settings live in a settings file that Git ignores, and the example file contains no real values.

### NFR-5 Accessibility (self-imposed target: WCAG 2.2 AA)

- Text contrast is at least 4.5:1. [R 3.5]
- Body text on guest pages is at least 18 px. [brief, review]
- The site works at 200% zoom and at 320 px width.
- Everything can be done with a keyboard, and the keyboard focus is always visible.
- Buttons and other touch targets on guest pages are at least 44 × 44 px. The WCAG AA minimum is 24 × 24 px; larger targets suit older guests.
- Every field has a label, and errors follow FR-22.
- The site does not ask for what the link already knows, such as names.
- Any animation respects the phone's "reduce motion" setting and can be skipped.

### NFR-6 Ease of use

- Phone first, for all ages. A PC shows the phone layout; a wider layout is an If-time item (section 3.3). [brief]
- Every screen has one obvious next step.
- Plain, warm Norwegian (bokmål) with a cosy tone, also in error messages.
- An older guest can complete a household RSVP correctly and without help in under 10 minutes (SM-3).

### NFR-7 Performance and size

- Pages load in under 3 seconds on an ordinary phone on 4G.
- Sized for about 70 guests and 5 admin users. No further scaling is needed.

### NFR-8 Runnability (course version)

- The app runs locally on an ordinary PC (Windows, macOS or Linux) by following the README. It needs no separate database server and none of Rikke's accounts or keys. [brief]
- Installing and starting the app and running the tests take no more than 15–20 minutes (SM-5).

### NFR-9 Maintainability

- The code is checked by a linter and a formatter.
- All automated tests run with one command.
- Settings that differ between local and production are documented in `.env.example`.
- Stories refer to the requirement IDs in this PRD, so every feature can be traced back to a requirement.

## 7. Constraints, dependencies and assumptions

### Constraints

- **Team.** Rikke is a solo developer, early in learning to program. She builds with AI assistance, using the BMAD method.
- **Dates.** The timeline is in section 1, and the tier dates are in section 3.1a.
- **Course requirement.** The app must be full-stack with one database. The technology is chosen in the architecture document.
- **Public repository.** Everything in the repository is public, so it holds only fictional data.

### Hardingasete (asked 2026-11-06)

- **Q1: Beds and cabins.** Answered: renting the whole place gives 75 beds (90 with the new sleeping house) from Friday afternoon to Sunday morning, more than there are guests, so the form needs no bed limit (Rikke, 2026-11-07; price sheet 2026-11-16). Outside the site, the couple allocates the cabins.
- **Q3: Prices.** Answered with the 2026 prices; the 2028 prices come at the end of 2027 ([Hardingasete's answers](../../research/hardingasete/svar-hardingasete-2026-11-16.md)). Accommodation is priced for the whole place, not per bed, so the couple sets the guests' cabin price per person (FR-32, FR-64).
- **Q4: Paying Hardingasete directly.** No: guests pay the couple, and the couple pays Hardingasete in one payment (2026-11-16). FR-34 is unchanged.
- **Q2** is partly answered; see section 8.

### Assumptions

- Guests get their link digitally and can open it on a phone or a PC.

## 8. Open questions

| ID | Question | Owner | Blocks the PRD? | Revisit when |
|---|---|---|---|---|
| Q2 | When and in which format does Hardingasete need the final numbers? Partly answered 2026-11-16: at the start of 2028; the exact date and the format are not set. The 2028 prices come before that, at the end of 2027, so invitations can wait for them (section 3.2). | Rikke | No | Hardingasete sets the date |
| Q7 | ~~How do two or three guests, including older ones, feel about paying for meals? Affects the wording in FR-32.~~ Closed 2026-11-16: Rikke asked older guests, and they find it fine to pay. FR-32 keeps its short, friendly note on why guests pay; no stronger explanation is needed. | Rikke | No | — |
| Q8 | ~~Is the teacher fine with the consent model differing from the first brief?~~ Closed 2026-11-16 by Rikke without asking the teacher: the change makes the model stricter, not looser (GDPR Art. 7(4): the RSVP no longer depends on consent), and the reason is written down in the brief's addendum and in FR-26 to FR-31. The teacher's feedback had already settled the expected-results list: in the tests and the README (FR-69). | Rikke | No | — |
| D12 | ~~In production, should the programme and the practical information be editable in the admin area?~~ Closed 2026-11-16: yes, as plain text per section, couple only, built in 2027; pictures and layout stay in the code (architecture AD-17). | Architecture | No | — |
| D14 | ~~Store link codes hashed or in plain form?~~ Closed 2026-11-16: plain form, because FR-51 needs the couple to copy a link at any time (architecture AD-6). | Architecture | No | — |
| D15 | ~~Database and technology stack~~ Closed 2026-11-16, then revised 2026-11-30 for hosting: Django 6.1 on Python 3.14; SQLite locally and PostgreSQL through Neon in production, selected by `DATABASE_URL` (architecture AD-1, AD-5; [hosting spec](../../../implementation-artifacts/spec-hosting-and-launch-verification.md)). | Architecture | No | — |
| D16 | ~~Email provider in production; it must store data in the EU~~ Closed 2026-11-15: no email is needed after FR-43 to FR-45 were removed. | Rikke | No | — |

## 9. Changes from the product brief

Decided during the PRD on 2026-11-07. Each change is logged in `.memlog.md`.

| Topic | Brief | PRD | Why |
|---|---|---|---|
| Helpers | Full access for all admin users | Helpers can see but not change (FR-46) | Rikke wants only the couple to change data |
| Payment status | Paid or not paid, with undo (D6) | Amounts are registered, and the status is calculated: nothing to pay, not paid, part paid, paid or refund owed, and "Not answered" for a household that has not answered (FR-59, FR-60) | Rikke needs "part paid"; a status calculated from amounts can't drift away from the money actually received |
| "I have paid" | Optional (D6) | In v1, with amount and method (FR-35, FR-61) | Catches mismatches and avoids wrong reminders. Guests don't see the couple's confirmation; their own report is enough for them |
| Payment message | No household code; "Bryllup" + name (D8) | "Bryllup" + all the household's names, with a duplicate warning (FR-71) | A single first name isn't unique enough to match payments |
| Links | One per guest (brief); research assumed one per household | One per guest, with "I am …" already set to the owner (FR-1, FR-12) | Doesn't ask for what the link knows (WCAG 3.3.7), and deactivating a link affects only one person |
| First question | Not specified | "Who is coming?" first, then "the whole weekend?" (FR-14) | A review found that "Is everyone coming the whole weekend? No" feels like declining |
| Two people answering at once | Last save wins (C5) | The later sender sees the other answer first (FR-38) | With one link per person, two household members answering at the same time is likely |
| Allergy recipients | The consent names who can see the data | The consent also says that names and allergies go to Hardingasete's kitchen (FR-26) | The couple emails the allergies with names |
| "No allergies" | Not specified | An explicit choice per person (FR-25) | Lets the couple see who hasn't answered the question |
| Gift list | Format undecided | Simple text page with links, If time | Decided by Rikke |
| Guest contact details | Not specified | Optional phone and email per guest, entered by the couple (FR-49) | Makes follow-up easier for the couple. Claude proposed storing names only (data minimisation); Rikke chose otherwise, and the privacy page explains it (FR-66) |
| Prices | Not known yet | Invitations are not sent until the 2028 prices are known (section 3.2) | Avoids totals that change after guests have answered |
| Priority | Must and If time | Three tiers within v1 (section 3.1a) | The teacher's warning about time and scope |
| Link tracking | If time | Required before invitations, with an "invitation sent" record (FR-76, FR-77) | Without it, a link that never arrived looks like a slow guest |
| Unfinished answers | If time | Tier 1, kept on the guest's device (FR-78); moved from [2027] in the UX work 2026-11-11 | A phone call or a closed page must not lose an older guest's answer |
| Change notices to guests | If time | Out | The site would send messages itself, which the couple doesn't want |
| Running the site | Hosting in 2027 | Backups, monitoring, access, update rules, a pilot and a ready date of 1 November 2027 (section 3.2) | The pre-mortem review found that nothing kept the real site alive |
| New in v1 | — | "Needs attention" (FR-56), counts that open the people behind them (FR-55), the "Changed" marker (FR-39), settings in admin (FR-64, FR-65), the privacy page (FR-66), consent registered by the couple (FR-31), rules for counts (FR-73 to FR-75) | Came out of the user journeys and the reviews |
| Dropped | — | Email to the couple when an answer changes | Rikke: the overview is enough |
| Questions to the couple | An "Ask us" form on the site | Removed (FR-43 to FR-45); guests call or message the couple | Rikke's choice in the UX work, 2026-11-15: the phone numbers at the bottom of every guest page are enough |

## 10. Change log

| Date | Change |
|---|---|
| 2026-11-07 | First draft: user journeys UJ-1 to UJ-6, FR-1 to FR-69, NFR-1 to NFR-9. Four FRs deferred to 2027. |
| 2026-11-07 | Round 2: FR-5, FR-6, FR-9, FR-17, FR-42, FR-47, FR-49, FR-51, FR-57, FR-66 and FR-68 clarified; guest contact details added. |
| 2026-11-07 | Round 3: NFR-1, NFR-5 and NFR-7 confirmed; helpers see contact details (FR-66). |
| 2026-11-07 | After five input reconciliations and five reviews: priority tiers (section 3.1a); first question restructured (FR-14, FR-70); no silent overwrite (FR-38); payment message and fuller "I have paid" (FR-35, FR-71); "No allergies" (FR-25); count rules (FR-73 to FR-75); deadline moment (FR-41, FR-64); test data never in production (FR-72); legal bases (NFR-3); larger text (NFR-5); course success criteria SM-11 to SM-13 restored from the brief; journeys mark what comes in 2027. |
| 2026-11-07 | Production in 2027 (section 3.2): ready date 1 November 2027, backups, monitoring, access, update rules, device floor, pilot and privacy in operation. FR-76 to FR-78 added; link tracking and unfinished answers made required before invitations; change notices to guests moved to Out; D12 left to the architecture with Rikke's rule. |
| 2026-11-08 | Polish after a structure and language review (bmad-review): a fuller reading key and a note that quoted interface texts are working labels; the whole timeline in section 1; tier contents as lists (section 3.1a); constraints that were scope decisions moved to section 3.4; Q2 to Q4 moved to section 8; UJ-3 renamed; FR-13 leaves the order of later form steps to the UX phase; repeats in NFR-8 removed; the palette contrast check and a possible 2027 improvement moved to the addendum; about 40 wording fixes that remove ambiguities and contradictions without changing what is decided. |
| 2026-11-08 | Status set to final. |
| 2026-11-11 | From the UX work (`bmad-ux`, see `ux-designs/ux-aill-handle-it-2026-11-10/.memlog.md`): FR-18 (expected arrival) removed because the chosen days already show arrival; FR-42, FR-54 and the data table updated to match; hike "maybe" counted separately in FR-54. FR-7, FR-8 and UJ-1 step 1 changed to the new front page: sticky menu with a "Svar" button, "Svar" link in the deadline line, RSVP button and child-free note after the information. FR-78 (unsent answer kept on the device) moved from [2027] to tier 1; FR-18 taken out of the tier 1 list. Admin home reworked after Rikke's review of the mock-ups: "Needs attention" first (FR-56), answer progress, summary regrouped (whole weekend or not, who does not stay overnight) in FR-54 and UJ-4; UJ-4's leftover "expected arrival" removed. |
| 2026-11-14 | From the UX work (approved front page, `ux-designs/…/mockups/paper-ceremony-5.html`): the addendum's *Invitation reveal* no longer says "no sheet edges"; guest panels are paper sheets with soft edges because Rikke wanted real paper and a more solemn invitation. FR-7 clarifies that the first screen may show the deadline as a date alone, since FR-41 puts the full form next to the RSVP button. |
| 2026-11-15 | From the UX work (the section below the invitation, `ux-designs/…/.working/finer-details-9.html`): Rikke chose three topics instead of four. *Hardingasete and the area* is folded into *Practical information*, so guests find how to get there, where they sleep and the place itself on one page; directions are on that page, not on the front page. FR-8, FR-10 and UJ-1 step 2 changed to match; FR-8 no longer says "cards", since each topic is now a picture with one line beside it. Rikke also removed the "Ask us" link: FR-43 to FR-45 and SM-12 removed, D16 closed, and FR-42, FR-56, FR-67, UJ-4, UJ-6, the pilot, the data table and section 9 updated to match. |
| 2026-11-15 | From the UX work (the approved *Practical information* page, `ux-designs/…/mockups/info-praktisk.html`): the ceremony is in Strandebarm kirke, not on the farmyard, so FR-10 now names the ceremony and its time. Rikke moved the cabin times to the programme, so FR-9 gains them and FR-10 no longer lists "times". |
| 2026-11-15 | From the UX work (the approved *Programme* page, `ux-designs/…/mockups/info-program.html`): FR-9 now says the page tells guests that everything is voluntary, and calls the Friday activity a rebus, not a treasure hunt (Rikke). The programme order and the drinks note are in the addendum. |
| 2026-11-15 | From the UX work: Rikke renamed *About us* to *Our story* (*Vår historie*, with the line «Fra vi møttes til i dag.») on the front page, in the menu and as the page title; FR-8 changed to match. |
| 2026-11-15 | From the UX review (review-rubric-2.md R2-01, R2-09): FR-24 now places the status where the RSVP section was, with a sent line and link at the top, as decided in the UX work; FR-57 now describes the overview list plus a page per household, since the overview and the guest list became one admin page (approved render `ux-designs/…/mockups/admin-guests-1.html`). |
| 2026-11-16 | Hardingasete answered ([answers](../../research/hardingasete/svar-hardingasete-2026-11-16.md)): Q1 closed with the bed numbers, Q3 answered with the 2026 prices (2028 prices at the end of 2027), Q4 answered (guests pay the couple; FR-34 unchanged). Q2 partly answered: final numbers at the start of 2028, after the 2028 prices. Accommodation turned out to be priced for the whole place, so the guests' cabin price is set by the couple. |
| 2026-11-16 | From the architecture (`architecture/architecture-aill-handle-it-2026-11-16/ARCHITECTURE-SPINE.md`): D12, D14 and D15 closed in section 8. FR-26 and the NFR-3 table now say that "No allergies or dietary needs" is also stored only with consent (Rikke). The Django 6.2 LTS upgrade is added to the setup in section 3.2. |
| 2026-11-16 | Q8 closed by Rikke: the group decides the consent model itself, since the change from the first brief makes it stricter and is explained in the brief's addendum and FR-26 to FR-31. Two PRD reviews had already suggested closing it (`tilbakemelding-prd.md`, `review-sensorveiledning.md` SV-3). |
| 2026-11-16 | Q7 closed: Rikke asked older guests, and they find it fine to pay, so FR-32 keeps its short note. From the epics and stories (`epics.md`): FR-29 (the consent record) moved from tier 2 to tier 1, because consent is stored in the tier-1 guest flow anyway and adding the record later would change the same table twice. |
| 2026-11-16 | From the epics review (`../../reviews/review-epics-2026-11-16.md` A12, E4, E5): Rikke decided that a person's days must follow each other, so Friday and Sunday without Saturday is not possible (FR-14, FR-70). Why: it was the only day combination with no clear rule for overnight stay and breakfast, it is rare, and such guests can call the couple. FR-15 now says Saturday breakfast is offered to those present on both Friday and Saturday, since "present from Friday" also matched a guest present only on Friday. |
| 2026-11-23 | Reconciled with what Epic 1 built, as the Epic 1 retrospective asked (`../../../implementation-artifacts/epic-1-retro-2026-11-21.md`, R1–R3, action 2); approved by Rikke 2026-11-23. FR-6: the 400 page is the one impersonal error page (Story 1.8, AD-15). FR-7: the menu is sticky only on a screen at least 400px tall and 20em wide (Story 1.5). FR-10: the map button moved to Story 7.4. FR-60: Rikke's 2026-11-16 decision that a household that has not answered shows "Not answered" (Story 1.3), which had only an inline note, is now in this log and in the status table in section 9. |
| 2026-11-23 | SM-3: Rikke decided that the usability test runs locally on her machine, not on a public address, so the go-live hardening in section 3.2 is not needed before it. |
| 2026-11-29 | Story 7.4: Rikke instructed the build to use visible `[tid]`-style placeholders wherever the couple has not supplied times, addresses or travel details. This supersedes the original no-placeholder assertion for unknown values; it does not authorize invented facts. Editorial `[? ...]` questions are replaced with descriptive tokens, and the map link searches for the known venue name until its street address is confirmed. |
| 2026-11-30 | D15 was revised after the hosting decision: SQLite is used locally and PostgreSQL through Neon in production, selected by `DATABASE_URL` (AD-5 and the hosting spec). |
| 2026-12-04 | DW-37 ([placeholder guard](../../../implementation-artifacts/spec-7-4-placeholder-guard-and-4-4-first-member.md)): a test now stops any editorial placeholder on a guest page except these approved ones. Vår historie: «[stilling]» (Rikke, 2026-11-23: her job title is not decided before hand-in). Program: «[tid]», «[turmål og møtested]». Praktisk informasjon: «[adresse]», «[antall minutter]», «[antall timer]», «[antrekk]», «[kollektivtransport og eventuell skyss]», «[parkeringsinformasjon]», «[rute]», «[tid]», «[transport til og fra kirka]», «[turmål]», «[veibeskrivelse]» (Rikke, 2026-11-29). Each is removed from the test's list when its fact is filled in. |
| 2026-12-09 | Round five, part 1 ([spec](../../../implementation-artifacts/spec-runde-fem-innhold.md)), Rikke: FR-9 no longer lists the hike and the rebus in the programme; the hike is told about in a closed sheet for those who want to come early, above Friday, which also says Thursday 25 May is a public holiday and that nobody is expected to come early. The programme has Rikke's times, and the wedding is at 14.00, so «[tid]» and «[turmål og møtested]» are gone from the programme and «[tid]» from Praktisk informasjon, and left the placeholder test's list. |
| 2026-12-09 | Round five, part 2a ([spec](../../../implementation-artifacts/spec-runde-fem-skjema-tekst.md)), Rikke: FR-16 (the overnight question and «Rommene bookes»), FR-19 (read more as pop-ups), FR-26 (the shorter consent text, the rest in the privacy pop-up) and FR-32 (the pay note on the meals step only). |
| 2026-12-09 | Round five, part 2b ([spec](../../../implementation-artifacts/spec-runde-fem-dager.md)), Rikke: FR-14 has three day choices («hele bryllupshelgen», the same «og vi ønsker å komme tidligere», or days per person shown at once), and Thursday 25 May as a free day with no price or booking. FR-17 (the hike question) is removed, since the hike is only told about in the programme; FR-42, FR-54, UJ-4 and the data table no longer mention it, and FR-54 counts who comes on Thursday instead. |
| 2026-12-11 | Part B of the envelope spec ([spec](../../../implementation-artifacts/spec-konvolutt-apning.md)), Rikke: «kjør på med konvolutten». The envelope animation in 3.3 is built: on the first visit on a device a cover with watercolour 15, «Du er invitert!» and the green envelope with the bronze seal lies over the front page until the guest taps it; it opens into the invitation in about 6 seconds. It is the guest front page's one script, progressive enhancement only (architecture AD-21). The bronze seal is also the tab and home-screen icon. |
| 2026-12-13 | Part C of the envelope work ([spec](../../../implementation-artifacts/spec-konvolutt-forhandsvisning.md)): the green envelope image is used as the generic link preview on guest pages. It shows no guest name or private wedding details. Rikke confirmed the preview in SMS and Messenger on 2026-12-14. |
| 2026-12-14 | Story 7.4: Rikke supplied the church and Hardingasete addresses, departure time, ride-help wording, travel times from Bergen by car and bus, parking and EV charging, Saturday attire, and the suggestion to contact the couple about hikes. The map link gives directions to Tangavegen 131, 5620 Tørvikbygd. She asked to omit the approximate 11 km from guest-facing ceremony details, name Strandebarm kirke and prefix its street address with «Adresse»; the page gives the approximate 15-minute drive only. No Practical-page placeholders remain; «[stilling]» stays intentionally open at Rikke's request. MT-158 remains a phone check after deployment. |
| 2026-12-14 | Story 7.4: Rikke supplied her title as «Bussiness Development Manager». The obvious spelling error was normalized to «Business Development Manager» in Vår historie; its placeholder exception was removed, and the test now requires guest pages and templates to contain no unapproved placeholders. |
