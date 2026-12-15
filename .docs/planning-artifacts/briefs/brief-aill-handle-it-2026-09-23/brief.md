---
title: "Product Brief: AI'll handle it"
status: final
created: 2026-09-23
updated: 2026-12-14
---

# Product Brief: AI'll handle it

## Executive Summary

AI'll handle it is a wedding website that is also the invitation, for Rikke's wedding on 27 May 2028. The ceremony is at Strandebarm kirke; the celebration and weekend stay are at Hardingasete in Hardanger. Each of about 70 guests gets a personal link with practical information and a step-by-step household RSVP. Guests choose attendance and days, meals, overnight stays and allergy information, then see the household total and how to pay. They can contact the couple by phone or message if they have questions.

It replaces the usual approach: a photo invitation sent over Messenger, free-text replies, and an Excel sheet. That approach loses allergies and bed counts, costs the couple hours of chasing and checking, and can't keep 70 people up to date when plans change. Here, the couple gets one admin overview with attendance, meal counts, beds, allergies, payments and follow-up items.

The project is also Rikke's solo full-stack project for IBE160 Programmering med KI at Høgskolen i Molde, due mid-December 2026. The name refers to how it is built, with AI as a development partner. The site itself has no AI features. The PRD is the current source for detailed scope and acceptance criteria; this brief's change log records decisions that changed after the original proposal.

The goal is a finished website at the course delivery in December 2026. The scope is split in two: what must be finished by December, and what is added if time and capacity allow. Anything in the second group that isn't done by December is added before invitations go out in about December 2027. For the course, the site runs locally with fictional test guests; production hosting and real guest data come in 2027. A hosted demo is used for review and manual checks.

## The Problem

A three-day wedding weekend with about 70 guests means many details per guest: whether they are coming, which meals they want (Friday dinner, Saturday and Sunday breakfast), whether they need a cabin bed, allergies and dietary needs, and what they owe. Guests belong to households, and one person often answers for several people.

The default way to handle this is a photo of an invitation sent by Messenger, email and text, with guests replying in free text and the couple copying answers into Excel. This breaks down in predictable ways:

- **Information gets lost or garbled.** Replies are scattered across channels and written differently by everyone. Missing an allergy means a guest gets food they cannot eat. Missing a bed count means a guest has nowhere to sleep.
- **The couple spends hours chasing, checking and re-typing.** Every answer has to be found, read, interpreted and entered by hand, then double-checked against the numbers sent to the venue.
- **Guests get confused.** The programme, prices, dress codes and practical details live in a single image or a long message that is hard to look up later.
- **Changes don't reach everyone.** When a time, price or plan changes, the couple has to message every guest again and hope they read it.

## The Solution

The couple creates guests and households in the admin area and sends each guest their personal link. A household is a couple or a family, so one person can answer for everyone in it.

**For guests**, the site is the one place for everything about the weekend: the programme, practical information, house rules (child-free, as little phone use as possible) and an introduction to the couple. Guests answer for their household: who is coming; whether everyone comes Friday–Sunday, everyone also comes Thursday, or each person's days are chosen separately; overnight stays; paid meals; and optional allergy details with per-person consent. Thursday is a free early-arrival day. The form does not ask for an expected arrival time or hike RSVP; the Friday hike is described in the programme's early-arrival sheet. Guests can come without staying overnight, for example only for the wedding day. The respondent is set to the personal link's owner and can be changed to another household member. Before each paid choice, guests see its price; the couple covers Saturday lunch and dinner. Guests see the household total and how to pay. If something is unclear, they can call or message the couple using the contact details on the guest pages.

- Cabin accommodation at Hardingasete for the whole weekend (the whole weekend or nothing, confirmed by Hardingasete).
- Friday dinner.
- Saturday breakfast.
- Sunday breakfast.

Saturday lunch and dinner are paid by the couple. The form adds up what the household owes and shows how to pay by bank transfer or Vipps, with a message showing that the payment is for the wedding.

**For the couple**, an admin area replaces the Excel sheet. It shows who is coming and who hasn't answered, meal counts for every meal, beds needed, allergies by name, what each household owes and whether it has paid, and what needs attention. Helpers can see the information but cannot change it. Answers lock at the RSVP deadline; the couple can still edit answers, move people between households, or remove a guest. The couple passes the numbers on to Hardingasete themselves.

## Who This Serves

- **Guests (about 70, all ages).** Some are confident on their phones, some are not. A few may not speak Norwegian. They need to understand the weekend, answer once, and know what they owe. Success means they never have to ask the couple something the site already answers.
- **The couple (Rikke and partner).** They need numbers they can trust when talking to Hardingasete, and to stop chasing replies. Success means one screen replaces Excel, the message threads and the double-checking.
- **Helpers (toastmaster, maid of honour, best man).** They share the admin view, so they can follow what concerns them without going through the couple.

**Easy to use for everyone.** Many guests are older and not used to technology, so the site must be easy to use on a phone: large, readable text, good contrast, clear labels on every form field, clear messages when something is missing or goes wrong, and full keyboard navigation.

## What Makes This Different

Free services like Joy, Zola and The Knot already handle a basic RSVP. Their shape doesn't fit this wedding:

- **Households answer together.** Each guest has a personal link, but a family or couple can answer as one.
- **A three-day weekend with paid add-ons.** Guests tick the meals and accommodation they want, see the price of each, and the household pays the couple by bank transfer or Vipps, which is common in Norway.
- **An invitation that feels like one.** A paper envelope opens into the invitation on a guest's first visit on that device (implemented in the course build).
- **Norwegian first, with the couple's own look.** Sage green, soft white and dark wood, not a template.

The honest advantage isn't technology. It's fit. This is built for exactly one wedding, by someone who knows every guest. It avoids paying for, or compromising with, a generic product. It's also a learning project that ends in something that will actually be used.

## Success Criteria

**Course delivery (mid-December 2026)**
- The full guest flow works end to end on a phone: open personal link, RSVP for the household, tick paid options, see the total and how to pay.
- The admin overview shows correct counts (attendance, meals, beds, allergies, payments) for a fictional test guest list. The list has expected numbers worked out by hand, and automated tests check the app against them.
- Answers lock at the RSVP deadline, and the admin can still override them.
- Guest pages show the couple's contact details so a guest can call or message with a question; the course version has no question form or email sender.
- Someone who doesn't know the project can run the app locally by following the README, with seeded test guests and households, test links and a test admin user, without any of Rikke's accounts or keys.
- A complete prompt log backs the reflection report.

**Easy to use for everyone (usability test in the first week of December 2026)**
- An older relative who is not comfortable with technology completes the RSVP for their household on Rikke's phone or PC without help, in under 10 minutes. The course version runs locally, so the test uses Rikke's device and fictional guest data.
- The couple can find any number Hardingasete asks for in under a minute.

**Long-term goals for the real wedding (not measured in the course)**
- 90% of households answer through the site before the RSVP deadline, without being chased.
- Zero allergy or bed mistakes at Hardingasete.
- The couple never opens Excel for guest logistics.
- Few guests message the couple with questions the site already answers.

## Scope

**Must: finished, stable and tested by mid-December 2026**
- Admin creates guests and households and gets each guest's personal link.
- Personal link per guest; households (a couple or a family), with one person answering for all.
- Information pages: weekend programme, practical info (address, times, dress codes, transport), about the couple, house rules. Kept simple.
- RSVP for each household, filled in by any one member, with the respondent selected from the link's household. Guests choose who is coming and the days (the whole Friday–Sunday weekend, Thursday–Sunday for everyone, or days per person), then paid options (accommodation for the whole weekend, Friday dinner, Saturday breakfast, Sunday breakfast) with prices shown before choosing, and optional allergies by category with per-person consent. Thursday is free and has no overnight or meal choice. There is no expected-arrival or hike question. Meals are independent of accommodation. The form goes step by step, has a check page and receipt, shows the household total and payment details, and locks at the RSVP deadline. After the deadline, guests see a message with the couple's contact details. Concurrent edits are detected so one household member does not silently overwrite another's answer.
- Consent: the RSVP can always be sent. Allergy details and the explicit «No allergies or dietary needs» answer are saved only with separate per-person consent. The consent step says what the data is for, asks consent per person and explains withdrawal; a privacy pop-up gives the details about recipients and the kitchen. The respondent confirms that other household members know and agree. With no consent, allergy information is not saved and guests can tell the couple directly.
- Admin for the couple and read-only helpers: login; overview of attendance, meal counts, beds, allergies and payment status; attention list; marking items as handled; guest list, links, answer edits and overrides, payments and settings.
- Guests contact the couple by phone or message using the details on the guest pages; there is no site question form or email forwarding.
- Easy to use on a phone for guests of all ages (see Who This Serves). Also works and is easy to read on a PC, using the phone layout.
- Local setup for development and assessment: seed data with fictional guests and households, test links and a test admin user.

**If time and capacity allow: by December 2026 if possible, otherwise before invitations go out in about December 2027**
- ~~Letter-opening invitation on the first visit; straight to the site on later visits.~~ Built in the course version (envelope, first visit on each device).
- Speech sign-ups that reach the toastmaster.
- Gift list page.
- Link tracking: which households have started on the site (for example clicked "Start" or saved an answer). Loading the page doesn't count, because chat apps and email scanners open links by themselves.
- An English version of the site, switched with a language button at the top. Until then, guests who don't read Norwegian ask the couple directly.
- Email or SMS notifications to guests when information changes.
- ~~A layout that makes use of the larger PC screen.~~ Admin overview tables are adapted for PC; the guest site remains phone-first.
- A printer-friendly page in admin with the numbers the couple passes on to Hardingasete.

**Out**
- Online payment. Households pay the couple by bank transfer or Vipps outside the site.
- The site sending invitations. The couple sends each link by Messenger, SMS or email.
- Guest questions through a site form or email integration; guests call or message the couple directly.
- The site sending answers or numbers to Hardingasete. The couple does that themselves.
- Guest accounts and passwords. The personal link is the login.
- Production hosting with real guest data for the course delivery. The course version runs locally; a hosted demo is used for review.

**Constraints and open questions**
- Solo developer, early in learning to code. Delivery mid-December 2026.
- Must be full-stack with a database (course requirement). A simple full-stack solution with one database, chosen and justified in the architecture document. An AI feature in the site is not required. AI is used in the development process and documented in the prompt log.
- Prices from Hardingasete are known only for 2026, so they must be easy to change.
- Open: the form of the gift list (static list, external link, or gifts guests can reserve).
- Hardingasete answered on 2026-11-16 ([answers](../../research/hardingasete/svar-hardingasete-2026-11-16.md)): 75 beds for the whole weekend (accommodation is the whole weekend or nothing), the 2026 prices (the 2028 prices come at the end of 2027), and guests pay the couple, who pays Hardingasete. Open: the exact date for final numbers, which is at the start of 2028. The RSVP deadline is set about two weeks before it.

## Data and Privacy

The repository is public, and allergies are health data under GDPR. GDPR is assumed to apply: the site is online and uses outside hosting, and the exemption for purely private use is narrow (see the [research](../../research/user-voice-wedding-website-pre-prd-2026-11-06/research.md), section 3).

- **Only fictional data in the repository.** All development, testing, seed data, screenshots and the usability test use fictional guests. Real names, guest lists, allergies and payment details are never committed and never pasted into AI tools.
- **Real data only in production.** Real guest data lives only in the production database, which is set up in 2027 and hosted in the EU/EEA.
- **Secrets outside Git.** Keys and real passwords live in a `.env` file that Git ignores. The repository has a `.env.example` without real values. The test admin user is fictional, exists only in local seed data, and its login is documented in the README.
- **Consent.** Consent covers only allergies and dietary needs and is not a condition for sending the RSVP (GDPR Art. 7(4)). It is recorded separately per person; the short step text links to a privacy pop-up with recipient and purpose details. The site stores when consent was given and which text was shown, and consent can be withdrawn through the same link (see Scope).
- **Answering for others.** Consent is normally each person's own, and no source supports one adult consenting for another. The site therefore asks the person answering to confirm that the others know about it and agree, and collects only what the kitchen needs (allergy categories plus a short note, no diagnoses). This remaining risk is accepted and documented.
- **Access.** Only logged-in admin users can see guest answers. Each personal link shows only that guest's household, and links are long random tokens that are hard to guess. Page titles and link previews contain no names, because chat apps fetch and store the preview when a link is sent.
- **Deletion.** Real guest data is deleted no later than three months after the wedding, by 31 August 2028.

## Vision

The goal is a great weekend and a stress-free run-up to it. Guests arrive knowing what to expect, having answered once. The couple spends the last months planning the celebration, not chasing replies.

After the course, the site goes into production during 2027 and stays online until the wedding in May 2028. The couple owns hosting and its cost.

If time allows after the wedding, the site could become a keepsake: guests share photos and the couple posts a thank-you.

## Change Log

- **2026-09-26:** AI features removed from the site (cost, not a course requirement).
- **2026-10-23:** Updated after the course teacher's feedback (`tilbakemelding-product-brief.md`): separated the course delivery from the real wedding; moved real-wedding success criteria to long-term goals and production/hosting to the vision; made email forwarding optional with console logging; added local setup with seed data and test admin; added the Data and Privacy section; household answers use last-save-wins and show who last updated; usability test set to the first week of December.
- **2026-10-23 (review):** Scope split into "Must" and "If time and capacity allow" (the latter by December if possible, otherwise before invitations go out). Letter animation, speech sign-ups, gift list, link tracking, English version and change notifications moved to the second group. Added: admin creates guests and households; paid options listed with prices and ticked per guest; accommodation is the whole weekend or nothing; Saturday lunch and dinner paid by the couple; payment per household; prices not known yet; consent required to send the answer; usability requirements; EU/EEA storage; fictional test admin; sending answers to Hardingasete is out. Removed the week count from constraints. Added to "If time and capacity allow": a layout for PC and a printer-friendly admin page with the numbers for Hardingasete. Second review: the site must also work on a PC (using the phone layout), since the examiner runs it on a PC; only a layout tailored to the larger screen is "if time". Letter animation marked "if time" under What Makes This Different. Usability test done on Rikke's phone or PC, since the course version only runs locally.
- **2026-11-06:** Updated after research before the PRD ([research.md](../../research/user-voice-wedding-website-pre-prd-2026-11-06/research.md), decisions C1–C7 in [pre-prd-discovery.md](../../research/user-voice-wedding-website-pre-prd-2026-11-06/pre-prd-discovery.md)). Consent separated from the RSVP: the answer can always be sent, and consent covers only the optional allergy information, can be withdrawn and is recorded (GDPR Art. 7(4) and EDPB guidelines). The person answering confirms that the others in the household agree, and only what the kitchen needs is collected; the remaining risk is documented. Prices are shown before guests choose, with a short explanation, and the total stays stable. Link tracking now means that a household has started on the site, since chat apps open links by themselves. The person answering chooses who they are, and "last updated by" is shown before editing. Page titles and previews contain no names. GDPR is assumed to apply. Hardingasete's answers are listed as open.
- **2026-11-06 (decisions D1–D11):** Guests answer per person which days they come (Friday, Saturday, Sunday) and can come without staying overnight; meals are chosen independently of accommodation, and Hardingasete confirmed that accommodation is the whole weekend or nothing. The form goes step by step with a check page and a receipt page; the deadline is shown next to the button and on the receipt page. The payment message only shows that it's for the wedding (no household code). Payment status has undo, and the admin sees "paid X, now owes Y" if the total changes. Allergies are categories plus a short note; arrival time is optional fixed choices with "Don't know". Decisions in [pre-prd-discovery.md](../../research/user-voice-wedding-website-pre-prd-2026-11-06/pre-prd-discovery.md), section 2.
- **2026-11-07 (PRD):** The [PRD](../../prds/prd-aill-handle-it-2026-11-07/prd.md) changes some of the decisions in this brief. Where the two differ, the PRD applies. Its section "Changes from the product brief" lists every change with the reason. The main changes:
  - Helpers can see the admin overview but can't change anything.
  - Payments are registered as amounts, and the site calculates the status: nothing to pay, not paid, part paid, paid or refund owed. This replaces "paid" with undo and "paid X, now owes Y".
  - Guests can report "I have paid", with the amount and how they paid.
  - The payment message is "Bryllup" followed by all the household's names, with a warning if two households would get the same message.
  - If two household members answer at the same time, the later sender sees the other answer before sending. Last save no longer wins silently.
  - Link tracking and keeping an unfinished answer on the guest's device move from "if time" to required before invitations go out in 2027. Notifications to guests when information changes are out of scope.
  - Invitations aren't sent until the 2028 prices are known.
  - v1 is split into three priority tiers, so the most important parts are done first.
- **2026-11-16:** Hardingasete answered ([answers](../../research/hardingasete/svar-hardingasete-2026-11-16.md)). The constraints now give the beds, the 2026 prices and that guests pay the couple. Accommodation is priced for the whole place, not per bed, so the couple sets what each guest pays for the cabin.
- **2026-12-14:** Reconciled the summary and course scope with the PRD: the ceremony is at Strandebarm kirke and the celebration/weekend stay at Hardingasete; the RSVP includes the Thursday option but no expected-arrival or hike question; helpers are read-only; guests contact the couple directly instead of using a site question form; consent details open in the privacy pop-up. The envelope preview and PC admin tables are built. See current requirements and the full change history in [PRD section 10](../../prds/prd-aill-handle-it-2026-11-07/prd.md#10-change-log).
