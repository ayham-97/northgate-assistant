# Generated context review (Experiment 5, version C)

All 76 rules: the rule text (as the answer step receives it, without "Applies when"), the hand-written "Applies when" line it replaces, and the context Claude Haiku generated (`rag/contexts.py`, stored in `data/contexts_exp.json`).

**Review criterion:** flag any context that states where something goes, who handles it, or a condition that isn't explicitly in its own rule. Every context was read against its rule; an automated check also listed every role or place named in a context but not in its rule (it found only staff named as the person asking, e.g. "a receptionist is asked…", none as a destination).

**Result:** 2 flagged (FA-1.1, AP-1.2), regenerated after the prompt was tightened in general terms (see below); 1 noted, not flagged (MR-1.4). All other contexts: no routing, responsibility or condition beyond the rule.

## Regenerated contexts

Prompt change (general, applies to every future context): only restate routing (who handles something, where it goes, who to contact) and conditions that appear in the rule itself, and leave routing out when unsure; never combine cases the rule treats differently into one clause or list with a shared destination or condition; keep the rule's own scope (a room booking is not a booking of the building). Only the flagged rules were regenerated (`rag.ingest --experiment C --regenerate FA-1.1,AP-1.2`); the other 74 keep the context they were reviewed with.

| Rule | Before | After |
|---|---|---|
| FA-1.1 | A member reports a broken chair, a light out in their office, a door that won't close, or a room that's too hot or cold, and staff ask who to tell or what to do next. It also covers IT faults raised by members and washroom problems, which go to building management instead. | A member reports a broken chair, a faulty office light, a door that won't close, or a too-hot or too-cold room, and staff need to know where to start. Someone asks who deals with an IT fault inside the centre, or what to do about a washroom problem. |
| AP-1.2 | Staff are asked whether a client can get a renewal price or increase, flexible terms to keep them from leaving, or a lower early-exit amount. Other questions cover ending a lease for non-payment, sending a final notice, moving an onboarding client to another staff member, event quotes, staying late for an event, booking the building on a public holiday, or requesting a lease longer than one year. | A client asks about renewal prices or a rent increase, wants flexible terms to keep them from leaving, or wants their early-exit amount cut. Staff may also be asked about ending a lease over non-payment, sending a final notice, moving an onboarding client to a different staff member, event quotes, staying late for an event, public holiday bookings, or leases longer than one year. |

## All rules

### CO-1.1 About Northgate Workspace — OK

Rule text:

> **Rule:** Northgate Workspace is a business centre in ADGM, Al Maryah Island, Abu Dhabi, on levels 18 and 19 of Harbour Point Tower. It has 100 private offices, 90 desks (60 on level 18, 30 on level 19), 5 meeting rooms, an event space for up to 70 guests, and a café on each floor. Clients are companies licensed in ADGM or in the process of licensing, plus individual members.
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-1.2, CO-1.3

- **Old "Applies when":** Someone asks what Northgate is, where it is, or how big it is.
- **Generated context:** Staff are asked where Northgate is located, what the centre has (offices, desks, meeting rooms, event space, cafés), or who its clients are, for example when a visitor asks "where are you based?" or a prospect asks whether they can set up their ADGM company here.

### CO-1.2 Services overview — OK

Rule text:

> **Rule:** Northgate offers three kinds of contract. Annual contracts cover private offices, semi-private workstations and dedicated desks (CO-3.1, CO-3.2). Monthly memberships cover coworking (CO-3.3). Day passes cover single-day use (CO-3.4). Meeting rooms and the event space are booked separately (CO-3.5). Only annual contracts include a registered office address, which a company needs to apply for an ADGM licence.
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-3.1, CO-3.2, CO-3.3, CO-3.4, CO-3.5, CO-4.1

- **Old "Applies when":** Someone asks what Northgate offers or which option suits a client.
- **Generated context:** A client asks what kinds of contract Northgate offers, or whether a coworking membership or day pass can give them a registered address for an ADGM licence. Staff also get questions about which product fits a particular need, such as a single day's use, a booked meeting room or event space, or an office or desk on an annual contract.

### CO-1.3 Opening hours and centre access — OK

Rule text:

> **Rule:** Reception is staffed Monday to Friday, 8:00 to 18:00. Members on annual contracts (offices, booths, cubicles, dedicated desks) can enter the centre 24/7 with their access card. Coworking members and day-pass guests can use the centre Monday to Friday, 8:00 to 18:00 only.
> **Exceptions:** Reception is closed on UAE public holidays; 24/7 card access still works for annual-contract members.
> **Approval:** None
> **Related:** CO-1.4, CO-3.3, CO-2.3

- **Old "Applies when":** Someone asks when the centre or reception is open, or who can enter outside working hours.
- **Generated context:** Covers questions about when reception is open and when members can get into the centre, such as a client asking whether they can come in on a weekend or in the evening. Applies differently to annual-contract members with access cards, coworking members, and day-pass guests.

### CO-1.4 Public holidays and Ramadan hours — OK

Rule text:

> **Rule:** On UAE public holidays, reception is closed. During Ramadan, reception closes at 16:00 instead of 18:00. Exact dates and any other changes to hours are announced to staff and members a few days to a week in advance, because public holidays depend on official announcements.
> **Exceptions:** 24/7 card access for annual-contract members continues on public holidays and during Ramadan.
> **Approval:** None
> **Related:** CO-1.3

- **Old "Applies when":** Someone asks about opening hours on public holidays or during Ramadan.
- **Generated context:** A staff member is asked whether the centre or reception is open on a UAE public holiday or during Ramadan, or what the earlier Ramadan closing time is. It also covers questions about when holiday and Ramadan hours are announced, and whether annual-contract members can still get in with their access cards on those days.

### CO-2.1 Internal contacts: who to email for what — OK

Rule text:

> **Rule:** Use these addresses for internal requests:
> - Supplier invoices and payments: accounts.payable@northgate-workspace.ae
> - Client invoices, payments received and balances: accounts.receivable@northgate-workspace.ae
> - Budgets, refunds and finance approvals: finance@northgate-workspace.ae
> - Marketing campaigns, social media and event promotion: marketing@northgate-workspace.ae
> - Escalations approved by the Centre Manager: management@northgate-workspace.ae
> Northgate has no in-house legal team. Legal advice comes from the parent group's legal department: email the Senior Legal Counsel and copy the Legal Associate. Their names, and all individual staff emails, are in the Microsoft Teams directory.
> **Exceptions:** Urgent client complaints go to the Centre Manager first, not straight to management@.
> **Approval:** None
> **Related:** CO-2.2, CO-2.3, CO-5.2

- **Old "Applies when":** A staff member needs to know which team or address handles a request.
- **Generated context:** Staff asking which internal email address to use for a request, such as a supplier invoice, a client payment or balance question, a refund or budget approval, a marketing or event promotion request, or an escalation. Also covers questions about who to contact for legal advice and where to find individual staff emails.

### CO-2.2 Phone extensions and external calls — OK

Rule text:

> **Rule:** Northgate's landline is 02 000 2700. Internal extensions:
> - Reception, level 18: 2700
> - Reception, level 19: 2701
> - Meeting rooms: 2710 to 2714, one per room
> - Café, level 18: 2720
> - Café, level 19: 2721
> - IT Officer: 2730
> - Centre Manager: 2740
> To call an outside number from a centre phone, dial 9 first, then the full mobile or landline number. To reach an extension from outside, dial 02 000 followed by the extension.
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-2.1, CO-2.3

- **Old "Applies when":** Someone needs to call a team, a room or a person inside the centre, or make an outside call from a centre phone.
- **Generated context:** Covers staff questions about which internal extension to transfer a caller to, such as reception on level 18 or 19, meeting rooms, the cafés, the IT Officer or the Centre Manager. Also covers how to dial an outside number from a centre phone, or how a visitor or client reaches someone inside by phone from outside the building.

### CO-2.3 Building management and security — OK

Rule text:

> **Rule:** Harbour Point Tower is managed by a separate company, Harbour Point Facilities, not by Northgate. Contact them for:
> - Air conditioning that is too hot or too cold, when the Office Assistant can't fix it (FA-1.1)
> - Washrooms: anything broken, blocked or not cleaned
> - Lobby access, visitor passes at the building entrance, and parking
> - Building-wide maintenance outside the centre
> Contacts:
> - Building management: bm@harbourpoint-facilities.ae, 02 000 3100
> - Lobby desk: lobby@harbourpoint-facilities.ae, 02 000 3101
> - Building security (24/7): 02 000 3102
> Problems inside the Northgate centre itself, such as furniture or room temperature, go to the Office Assistant first (FA-1.1); Wi-Fi and IT go to the IT Officer (CO-5.3).
> **Exceptions:** In an emergency, call building security first, then inform the Centre Manager.
> **Approval:** None
> **Related:** CO-1.3, CO-2.1, CO-5.2, FA-1.1

- **Old "Applies when":** Something concerns the tower, air conditioning, washrooms, lobby, parking or building security rather than the centre.
- **Generated context:** Staff are asked who handles building-level problems outside Northgate's own control, such as a broken or uncleaned washroom, lobby access or visitor passes at the entrance, parking, air conditioning the Office Assistant can't fix, or an emergency where building security needs calling. It also covers questions about whether a problem belongs to the building management company or to Northgate's own team.

### CO-3.1 Private offices — OK

Rule text:

> **Rule:** Private offices are lockable rooms on annual contracts, with 24/7 access. Two types:
> - Executive Office: from 12 sqm, from AED 11,500 per month
> - Standard Office: from 8 sqm, from AED 9,900 per month
> Both include: registered office address, secure Wi-Fi, a dedicated landline, 24/7 voicemail, 4 hours of meeting room use per month, member discounts, and access to networking events. Extra cost: P.O. box, call answering package, café purchases, and support services.
> **Exceptions:** Final prices depend on the specific office and contract length; quotes come from the sales team.
> **Approval:** Discounts on listed prices require the Centre Manager.
> **Related:** CO-1.2, CO-3.6, CO-4.1

- **Old "Applies when":** A client asks about private offices, their prices or what is included.
- **Generated context:** A client asks what private offices cost, what size they are, or what comes included, or whether a lockable office with 24/7 access is available. Someone also asks whether a discount on the listed office prices can be given, or why the final quote differs from the listed price.

### CO-3.2 Semi-private workstations and dedicated desks — OK

Rule text:

> **Rule:** For one person, on annual contracts, with 24/7 access:
> - Booth (enclosed semi-private workstation): from AED 4,200 per month, 4 hours of meeting room use per month
> - Cubicle (partitioned workstation): from AED 4,000 per month, 2 hours of meeting room use per month
> - Dedicated Desk (own desk in a shared area): from AED 3,700 per month, 2 hours of meeting room use per month
> All include: registered office address, secure Wi-Fi, member discounts, and networking events. Extra cost: dedicated landline, voicemail, P.O. box, call answering package, café purchases, and support services.
> **Exceptions:** None
> **Approval:** Discounts on listed prices require the Centre Manager.
> **Related:** CO-1.2, CO-3.6, CO-4.1

- **Old "Applies when":** A client asks about booths, cubicles or dedicated desks.
- **Generated context:** A client asks about a booth, cubicle or dedicated desk, or wants to know what a single-person annual contract costs and what it includes, such as meeting room hours, the registered address or extras like a landline or voicemail. A staff member asks whether a discount on one of these desks or workstations needs approval.

### CO-3.3 Coworking memberships — OK

Rule text:

> **Rule:** Coworking memberships are monthly and give access Monday to Friday, 8:00 to 18:00 only. There is no 24/7 access for memberships.
> - Flex Shared: AED 1,195 per month, shared areas only
> - Flex Desk: AED 1,495 per month, shared areas plus any free dedicated desk for the day, first come first served
> Both include secure Wi-Fi, member discounts and networking events. Extra cost: private storage, café purchases and support services. Memberships do not include a registered office address, so they cannot be used for an ADGM licence application.
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-1.3, CO-4.1

- **Old "Applies when":** Someone asks about coworking, hot desks or monthly memberships.
- **Generated context:** A receptionist or community manager gets asked whether a coworking membership (Flex Shared or Flex Desk) gives after-hours or weekend access, what the monthly cost is, or whether a coworking member can use their membership address to apply for an ADGM licence. It applies to prospects comparing monthly coworking against an annual office or desk, and to members asking what their plan includes.

### CO-3.4 Day passes — OK

Rule text:

> **Rule:** Day passes are for one person for one day, during reception hours:
> - Coworking Day: AED 130, shared area
> - Desk Day: AED 240, a dedicated desk for the day
> - Office Day: AED 550, a private office for the day
> All include secure Wi-Fi and 2 complimentary coffees. Pay at reception; photo ID is required.
> **Exceptions:** Office Day depends on availability; reception confirms before payment.
> **Approval:** None
> **Related:** CO-1.3, CO-4.1

- **Old "Applies when":** A visitor asks to work at Northgate for a day.
- **Generated context:** A visitor or prospective member asks about buying a one-day pass for coworking, a desk or a private office, or wants to know what a day pass includes, what it costs, or whether they can pay and show ID at reception. Someone also asks whether an Office Day is available on the date they want.

### CO-3.5 Meeting rooms and event space — OK

Rule text:

> **Rule:** Five rooms can be booked by the hour or by the day:
> - Lounge Room (lounge seating, 6 people): AED 220 per hour, AED 1,300 per day
> - Meeting rooms 1 to 3 (10 people each): AED 180 per hour, AED 1,080 per day
> - Boardroom (20 people): AED 360 per hour, AED 2,150 per day
> All include complimentary drinks, Wi-Fi, a smart screen with video conferencing, a whiteboard and a flipchart. Catering costs extra. The event space holds up to 70 guests; it is quoted per event. Members use their monthly included hours first.
> **Exceptions:** None
> **Approval:** Discounts on room bookings require the Centre Manager.
> **Related:** CO-3.1, CO-3.2, CO-2.2

- **Old "Applies when":** Someone asks about booking a meeting room or the event space, or about room prices.
- **Generated context:** Staff get questions about booking the meeting rooms or the event space, such as a client asking how much an hour or a full day in the Boardroom or a meeting room costs, whether catering or drinks are included, or how many people the event space holds. They also cover members asking whether their included monthly room hours apply, and requests for a discount on a room booking.

### CO-3.6 Add-ons and extras — OK

Rule text:

> **Rule:** Items marked as extra cost are billed monthly on top of the package: P.O. box, dedicated landline (where not included), call answering package (AED 400 per month, FD-1.5), private storage, café purchases, printing and PRO support services. Items that need prior reservation, such as meeting rooms and access to partner locations, must be booked through reception before use.
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-3.1, CO-3.2, CO-3.3, CO-5.3

- **Old "Applies when":** A member asks whether something is included in their package or costs extra.
- **Generated context:** Covers questions about extra services that cost more than the base package, such as a P.O. box, a dedicated landline, call answering, printing, PRO support or private storage, and how they are billed. Also covers add-ons that must be booked through reception beforehand, such as meeting rooms or partner locations, when a member or staff member asks whether they need to reserve something first.

### CO-4.1 Onboarding paths by contract type — OK

Rule text:

> **Rule:** Each contract type has its own onboarding path:
> - Annual contracts (offices, booths, cubicles, dedicated desks): proposal, KYC documents and compliance approval, lease agreement and first invoice, client signature, countersigning, payment confirmed, then welcome email and move-in setup. Full steps are in ON-1.1 to ON-1.6.
> - Monthly coworking: signed on the spot. The member fills in the membership form and shows a passport or Emirates ID; the first month is paid in advance and an access card is issued. No KYC review and no registered address.
> - Day passes: photo ID and payment at reception on the day.
> **Exceptions:** Clients still applying for an ADGM licence wait for their licence before the welcome email and move-in setup (ON-1.5).
> **Approval:** None
> **Related:** CO-1.2, CO-3.1, CO-3.2, CO-3.3, CO-3.4, ON-1.1

- **Old "Applies when":** Someone asks how a new client signs up, or what is needed for a particular package.
- **Generated context:** Covers questions about how a new client gets onboarded, such as what steps follow a proposal for an office, booth, cubicle or dedicated desk, or what a coworking member or day-pass guest needs to bring and pay when signing up. Also covers staff asking whether a client applying for an ADGM licence must wait for the licence before the welcome email and move-in setup.

### CO-5.1 Team roles — OK

Rule text:

> **Rule:** The Northgate team:
> - Centre Manager: leads sales and operations for the centre and is the first contact for new clients.
> - Receptionists: front desk, visitors, calls, mail and day-to-day member requests.
> - Guest Relations: also at the front desk; support sales and run client onboarding when assigned by the Centre Manager.
> - Compliance Officer: reviews KYC documents and approves or rejects new clients.
> - Office Assistant: supports the team with administrative tasks and small fixes inside the centre, such as furniture or room temperature.
> - IT Officer: basic IT support for staff and members.
> - Café staff: run the café on each floor.
> - Cleaners: an outsourced company cleans the centre. Washrooms are cleaned by building management (CO-2.3).
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-5.2, CO-5.3, ON-1.1

- **Old "Applies when":** Someone asks who does what, or who to go to for a task.
- **Generated context:** Covers questions about who on the Northgate team handles what, such as who a new client should contact first, who reviews KYC documents, who fixes furniture or room temperature, who deals with visitors and calls, and who cleans the centre or washrooms.

### CO-5.2 Escalation — OK

Rule text:

> **Rule:** Anything involving money, such as discounts, waivers, refunds or payment plans, goes to the Centre Manager. So does anything a staff member doesn't know how to handle or can't resolve. Staff should not promise a client anything about money before the Centre Manager approves it.
> **Exceptions:** In an emergency, call building security first (CO-2.3), then inform the Centre Manager.
> **Approval:** Centre Manager.
> **Related:** CO-5.1, CO-2.1

- **Old "Applies when":** A staff member is unsure how to handle a request, or a client asks for something involving money.
- **Generated context:** A client asks for a discount, a refund, a waiver or a payment plan, or a staff member is unsure how to handle a request or problem they can't resolve. It covers what to do before any money is promised and when to pass the matter to the Centre Manager.

### CO-5.3 IT support for members — OK

Rule text:

> **Rule:** The IT Officer helps staff and members with basic IT support, such as Wi-Fi connection, printing and phone issues, free of charge. Setup work, such as installing monitors or other equipment, is charged at AED 300 per hour.
> **Exceptions:** None
> **Approval:** Waiving the AED 300 per hour charge requires the Centre Manager.
> **Related:** CO-5.1, CO-2.2, CO-3.6

- **Old "Applies when":** A member asks for IT help or asks whether IT support costs extra.
- **Generated context:** A member asks for help with Wi-Fi, printing or a phone problem, or wants a monitor or other equipment installed, and staff need to know whether IT support is free or chargeable. It also covers when someone asks whether the AED 300 per hour setup fee can be waived.

### SL-1.1 Handling new enquiries — OK

Rule text:

> **Rule:** Enquiries come in by email, phone, walk-in, the website form and partner agents. Whoever receives the enquiry logs it in the CRM as a new lead the same day, with the contact details, what the client is looking for and how they heard about Northgate. Reply to the client within one business day and inform the Centre Manager, who leads sales.
> **Exceptions:** Walk-in visitors who want a day pass are served at reception straight away (CO-3.4).
> **Approval:** None
> **Related:** SL-1.2, SL-1.6, CO-5.1

- **Old "Applies when":** A potential client contacts Northgate, or a staff member receives an enquiry and isn't sure what to do with it.
- **Generated context:** A new enquiry arrives by email, phone, walk-in, the website form or from a partner agent, and the staff member who receives it needs to log it as a lead in the CRM, reply to the client within a business day, and tell the Centre Manager. It also covers walk-in visitors asking about a day pass, which reception handles on the spot instead.

### SL-1.2 Tours — OK

Rule text:

> **Rule:** Tours are given by Guest Relations only; receptionists do not give tours. Reception can book the tour and hand the visitor over to Guest Relations. Show only offices and desks that are currently available, and share list prices from CO-3.1 to CO-3.5 only. Do not offer discounts or special terms during a tour; pass any such request to the Centre Manager. Update the lead status in the CRM after the tour.
> **Exceptions:** None
> **Approval:** None
> **Related:** SL-1.1, SL-1.3, RN-1.5

- **Old "Applies when":** A potential client wants to see the centre, or a staff member is asked to give a tour.
- **Generated context:** A client asks a receptionist to show them around the building, or wants to book a viewing of offices or desks. Someone asks whether they can get a discount or special terms while they are being shown the space, or what prices apply during a visit.

### SL-1.3 Proposals — OK

Rule text:

> **Rule:** Proposals are prepared by the Centre Manager, or by Guest Relations on the Centre Manager's instruction, using the standard proposal template and the current price list. Proposals are valid for 14 days. Any discount in a proposal must be approved by the Centre Manager in writing before the proposal is sent; never agree a discount verbally.
> **Exceptions:** None
> **Approval:** Discounts require the Centre Manager.
> **Related:** SL-1.2, RN-1.5, ON-1.2, BI-1.3

- **Old "Applies when":** A client asks for a quote, or a staff member is preparing or sending a proposal.
- **Generated context:** Staff are asked who writes a proposal for a prospective client, how long a proposal stays valid, or whether they can promise a discount on a quote. Typical questions include a client asking for a price offer in writing, someone wanting a discount agreed over the phone, or a receptionist unsure whether they may send a proposal themselves.

### SL-1.4 Questions about ADGM licensing — OK

Rule text:

> **Rule:** Staff can explain that an annual contract at Northgate includes a registered office address, which a company needs to apply for an ADGM licence, and that coworking memberships do not. The licence application itself is made with ADGM, not with Northgate. Northgate's PRO support can help with paperwork at extra cost. Staff must not advise clients on which legal structure or licence type to choose; refer those questions to ADGM or the client's own advisers.
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-1.2, CO-3.3, CO-3.6, ON-1.5

- **Old "Applies when":** A client asks about getting an ADGM licence, what Northgate can do for it, or which licence they need.
- **Generated context:** Staff get asked whether a client can use Northgate to set up or license a company with ADGM, such as whether a coworking membership is enough or an annual contract is needed. This covers questions about registered office addresses, PRO paperwork support, and requests for advice on which legal structure or licence type to pick.

### SL-1.5 Partner agent referrals — OK

Rule text:

> **Rule:** Real estate agents can refer clients to Northgate. The agent must register the client with Northgate before the first tour, so the referral is recorded in the CRM. The agent's commission is 10% of the first year's rent, and it is paid only after the client has signed the lease and the first payment has been received. Send the commission request to accounts.payable@northgate-workspace.ae with the signed lease and payment confirmation.
> **Exceptions:** No commission is paid if the client was already a lead in the CRM before the agent registered them.
> **Approval:** Every commission payment requires the Centre Manager.
> **Related:** SL-1.1, SL-1.6, CO-2.1

- **Old "Applies when":** An agent refers a client, or asks about their commission.
- **Generated context:** Staff get questions from real estate agents who bring clients to Northgate, such as whether the agent has to register the client before a tour, how agent commission is calculated and when it gets paid, and where to send a commission request. They also cover cases where an agent claims a commission for someone who was already a lead in the CRM.

### SL-1.6 Lead statuses in the CRM — OK

Rule text:

> **Rule:** Every lead in the CRM must be marked with the status that matches where it stands, and kept up to date at every step, from first contact to signed or lost. When a lead is lost, record the reason. Signed clients move into onboarding (ON-1.1).
> **Exceptions:** None
> **Approval:** None
> **Related:** SL-1.1, SL-1.2, SL-1.3, ON-1.1

- **Old "Applies when":** A staff member updates a lead, or needs to know where a potential client stands.
- **Generated context:** Staff asking how to record a lead's progress in the CRM, what status to give a prospect at each stage, or what to do when a deal falls through and a reason is needed. It also covers moving a lead to onboarding once they have signed.

### RN-1.1 When renewals start — OK

Rule text:

> **Rule:** Renewal conversations start 3 months before a client's lease ends. The client must give written notice at least 2 months before the lease end date if they do not want to renew. If no notice is received by then, the Centre Manager follows up with the client directly.
> **Exceptions:** None
> **Approval:** None
> **Related:** RN-1.2, RN-1.6

- **Old "Applies when":** A client's lease is approaching its end date, or someone asks when renewal talks should begin.
- **Generated context:** Use this when a client's lease is coming up for renewal, or when a staff member asks when to start the renewal conversation, what notice a client must give if they are leaving, or what happens if a client says nothing before the deadline. It covers the timing of renewal talks and written notice of non-renewal, not renewal prices or the steps after a client agrees to renew.

### RN-1.2 Annual price increase at renewal — OK

Rule text:

> **Rule:** At renewal, rent usually increases by 3% to 5%. The Centre Manager decides the increase for each client, based on market prices and the client's history. Outgoings and the service package follow the current price list.
> **Exceptions:** When Northgate changes its overall price list, renewing clients move to the new prices instead of the usual increase.
> **Approval:** Centre Manager.
> **Related:** RN-1.3, RN-1.4, RN-1.5

- **Old "Applies when":** A client is renewing, or asks how much their rent will go up.
- **Generated context:** A client asks how much their rent will go up when their lease renews, or whether the price list change means they pay the new rates. Covers questions about renewal rent increases, how outgoings and service package prices are set at renewal, and when a price list change replaces the usual increase.

### RN-1.3 Lease length — OK

Rule text:

> **Rule:** Annual contracts are for one year and are renewed year by year. Northgate does not offer multi-year leases as standard. If a client asks for a longer lease, pass the request to the Centre Manager; longer terms are only considered for very large clients and are handled by the Centre Manager and senior management.
> **Exceptions:** None
> **Approval:** Centre Manager and senior management.
> **Related:** RN-1.2, CO-5.2

- **Old "Applies when":** A client asks for a lease longer than one year, or asks whether the price can stay the same for several years.
- **Generated context:** A client asks for a two-year or longer contract instead of the usual one-year renewal, or someone wonders whether a multi-year lease is available. It covers how annual contracts roll over year by year and what to do when a client requests a longer term.

### RN-1.4 Keeping at-risk clients — OK

Rule text:

> **Rule:** If a client says they may leave because of price, the Centre Manager can offer flexible terms to keep them. Options include a smaller increase or a security deposit of one month's rent instead of two. Staff must not offer any of these themselves; pass the conversation to the Centre Manager.
> **Exceptions:** None
> **Approval:** Centre Manager.
> **Related:** RN-1.2, RN-1.5, BI-1.3, CO-5.2

- **Old "Applies when":** A client is unhappy with the renewal price or says they might not renew.
- **Generated context:** A client says they might leave over the renewal price, or asks whether they can get a smaller increase or a lower deposit to stay. Staff member wonders whether they can offer these terms themselves or should hand the conversation to the Centre Manager.

### RN-1.5 Discounts — OK

Rule text:

> **Rule:** Discounts apply to rent only, never to outgoings or the service package. Every discount must be approved by the Centre Manager in writing before it is mentioned to the client, and recorded in the CRM. Never agree a discount verbally.
> **Exceptions:** None
> **Approval:** Centre Manager.
> **Related:** SL-1.3, RN-1.2, RN-1.4, CO-5.2

- **Old "Applies when":** A client asks for a discount, or a staff member is unsure whether a discount was approved.
- **Generated context:** A client asks for a discount on their rent, or on outgoings or the service package, or a staff member is tempted to promise a reduction on the phone or in person. Covers questions about what discounts are allowed, who signs them off, and whether a verbal promise is enough.

### RN-1.6 Renewal steps — OK

Rule text:

> **Rule:** Once the client agrees to renew:
> - Send the renewal proposal with the new price, approved by the Centre Manager.
> - Inform the Compliance Officer that the client wants to renew. The Compliance Officer reviews the client's folder; if any documents are needed, request them from the client and save them in the client's SharePoint folder. Wait for the Compliance Officer's confirmation before continuing.
> - Send the renewal agreement and invoice, then follow the same signing and payment steps as a new lease (ON-1.4).
> - Update the lease end date in the CRM.
> **Exceptions:** None
> **Approval:** Centre Manager approves the renewal price; Compliance Officer clears the renewal.
> **Related:** RN-1.1, RN-1.2, ON-1.3, ON-1.4

- **Old "Applies when":** A client has agreed to renew and staff need to know what to do next.
- **Generated context:** A client has just said yes to renewing their lease and staff want to know what to do next, such as sending the renewal proposal, notifying the Compliance Officer, issuing the renewal agreement and invoice, or updating the lease end date in the CRM. It also covers questions about who needs to sign off before the renewal goes ahead.

### ON-1.1 Who owns a new client — OK

Rule text:

> **Rule:** The Centre Manager is the first contact for a new client. Once the client confirms they want to proceed, the Centre Manager either handles onboarding personally or assigns it to a Guest Relations team member. The assigned person stays with that client until onboarding is complete, unless it is handed to a colleague for a clear reason, such as leave.
> **Exceptions:** None
> **Approval:** Reassigning a client requires the Centre Manager.
> **Related:** ON-1.2, CO-5.1

- **Old "Applies when":** Someone asks who is responsible for a new client, or who to contact about a client in onboarding.
- **Generated context:** A new client has come in and someone is asking who should handle them, or whether they can pass an onboarding client to a colleague, for example because of leave. It covers the Centre Manager as first contact, assigning onboarding to a Guest Relations team member, and who may reassign a client mid-onboarding.

### ON-1.2 Requesting KYC documents — OK

Rule text:

> **Rule:** After the client accepts the proposal, send them the standard KYC document list (the template in SharePoint) and the KYC form. The form must be filled in completely and signed by an authorised signatory of the client company. Do not send anything to compliance until all listed documents are received and the form is complete and signed.
> **Exceptions:** Monthly coworking members and day-pass guests do not go through KYC (CO-4.1).
> **Approval:** None
> **Related:** ON-1.1, ON-1.3

- **Old "Applies when":** A client has accepted a proposal for an annual contract.
- **Generated context:** A client has accepted the proposal and staff need to send them the KYC document list and form, or a colleague asks what the client must return before anything goes to compliance. It also covers questions about whether a monthly coworking member or day-pass guest needs KYC at all.

### ON-1.3 Compliance review — OK

Rule text:

> **Rule:** When all KYC documents and the signed form are received, create a folder for the client in SharePoint, save all documents in it, and send the review request to the Compliance Officer. If the Compliance Officer asks for additional documents, request them from the client, add them to the folder, and resend. Do not send a lease agreement until the Compliance Officer has cleared the client.
> **Exceptions:** If the Compliance Officer rejects the client, onboarding stops; inform the Centre Manager.
> **Approval:** Compliance Officer.
> **Related:** ON-1.2, ON-1.4

- **Old "Applies when":** KYC documents are complete, or the Compliance Officer has asked for more documents.
- **Generated context:** A staff member has received all of a new client's KYC documents and the signed form and needs to know what to do next, such as setting up the client's SharePoint folder and sending the review to compliance. It also covers what to do when the Compliance Officer asks for more documents or rejects the client, and when a lease can be sent.

### ON-1.4 Lease agreement, signing and payment — OK

Rule text:

> **Rule:** Once compliance clears the client, send the lease agreement and the first invoice. When the client signs the lease, send it for countersigning by Northgate straight away; you do not need to wait for the payment. Before sending the client the final countersigned copy, confirm the payment was received. Finance shares a list of payments received for the centre; check the client's payment against it.
> **Exceptions:** None
> **Approval:** None
> **Related:** ON-1.3, ON-1.5, CO-2.1

- **Old "Applies when":** A client has been cleared by compliance, has signed the lease, or is waiting for their final copy.
- **Generated context:** Covers what to do once compliance has cleared a new client, including sending the lease and first invoice, getting the signed lease countersigned by Northgate, and checking payment against Finance's list before the final copy goes to the client. Useful when a staff member asks whether they must wait for payment before countersigning, or how to confirm a client has paid before releasing the signed lease.

### ON-1.5 Incorporated clients vs clients applying for an ADGM licence — OK

Rule text:

> **Rule:** After the countersigned lease is shared and payment is confirmed:
> - If the client is already incorporated in ADGM, send the welcome email and ask for the details needed to prepare their access.
> - If the client is still applying for an ADGM licence, do not send a welcome email yet. Wait until they receive their licence, then follow up and ask for the welcome pack ADGM sends them: the trade licence, the business extract and the certificate of incorporation. Save these in the client's SharePoint folder, then send the welcome email as for an incorporated client.
> **Exceptions:** None
> **Approval:** None
> **Related:** ON-1.4, ON-1.6, CO-4.1

- **Old "Applies when":** A lease is complete and the next step depends on the client's licence status.
- **Generated context:** A client asks when they will get their welcome email, or whether it can go out before their ADGM licence has come through. Staff also ask what to do after the lease is countersigned and payment is confirmed, depending on whether the company is already incorporated or still applying for its licence.

### ON-1.6 Move-in setup — OK

Rule text:

> **Rule:** After the welcome email, prepare the client's move-in:
> - Register the lease on the ADGM real estate portal, so the client can receive their lease certificate.
> - Create the client's contacts in the CRM and update the floor plan.
> - Set up Wi-Fi access, and the landline if the package includes one.
> - Send the service directory, evacuation plan and phone guide.
> - Ask for signage details and how many access cards are needed, then order the signage and prepare the cards.
> - After move-in, move the client's SharePoint folder from "New Clients" to their floor, and return the signed welcome checklist to the Centre Manager within 2 days.
> **Exceptions:** None
> **Approval:** None
> **Related:** ON-1.5, CO-5.1

- **Old "Applies when":** A client's welcome email has been sent and they are preparing to move in.
- **Generated context:** A staff member has a new client who has just received the welcome email and needs the physical and admin setup for move-in, such as registering the lease on the ADGM portal, setting up Wi-Fi or a landline, ordering signage and access cards, or sending the service directory and evacuation plan. It also covers questions about moving the client's SharePoint folder after move-in or when the signed welcome checklist is due back to the Centre Manager.

### BI-1.1 What a monthly invoice includes — OK

Rule text:

> **Rule:** Annual-contract clients are invoiced monthly. The invoice has up to three parts: rent, outgoings (building service charges), and the service package. Add-ons from CO-3.6, such as the call answering package, café purchases or IT setup work, are added to the same invoice. Prices on invoices exclude 5% VAT, which is added on top.
> **Exceptions:** Coworking memberships are paid one month in advance as a single amount (CO-3.3).
> **Approval:** None
> **Related:** BI-1.2, CO-3.6

- **Old "Applies when":** Someone asks what a client is billed for each month or why an invoice amount looks different.
- **Generated context:** Staff get asked what appears on an annual-contract client's monthly invoice, such as whether rent, building service charges, the service package, or add-ons like call answering, café purchases or IT setup work are included, or whether VAT is shown on the invoice. It also covers questions about how coworking memberships are billed, since those are paid as a single monthly amount instead.

### BI-1.2 Due date — OK

Rule text:

> **Rule:** Payment is due 7 days after the invoice date. Example: an invoice dated 1 March is due on 8 March. Clients pay by bank transfer and send the payment confirmation to accounts.receivable@northgate-workspace.ae.
> **Exceptions:** None
> **Approval:** None
> **Related:** BI-1.1, BI-2.1

- **Old "Applies when":** Someone asks when a client must pay, or how many days a client is overdue.
- **Generated context:** A client asks when their invoice is due, how many days they have to pay, or how to send proof of payment after a bank transfer. Staff may also get questions about the due date calculation, such as what date an invoice dated on a given day falls due.

### BI-1.3 Security deposit — OK

Rule text:

> **Rule:** Annual-contract clients pay a security deposit equal to two months' rent. The deposit is based on rent only, not outgoings or the service package. It is refunded at the end of the lease, minus any unpaid amounts or damages.
> **Exceptions:** A lower deposit, such as one month's rent, can be agreed for a renewing client.
> **Approval:** Any deposit lower than two months' rent requires the Centre Manager.
> **Related:** BI-2.3, ON-1.4

- **Old "Applies when":** Someone asks how much deposit a client pays, or what the deposit covers.
- **Generated context:** A client on an annual contract asks how much security deposit they need to pay, or whether it can be reduced, for example when they are renewing. It also covers questions about whether the deposit includes outgoings or the service package, and what happens to the deposit when the lease ends.

### BI-2.1 Payment reminders before and after the due date — OK

Rule text:

> **Rule:** Follow this sequence for unpaid invoices:
> - 1 day before the due date: send a polite reminder with the invoice attached.
> - 1 to 7 days overdue: send a second reminder.
> - 8 to 21 days overdue: send a formal notice with the statement of account, warning that a late fee applies after 21 days.
> Log every reminder and the client's reply in the collections tracker.
> **Exceptions:** Clients on an approved payment plan follow the plan's dates instead (BI-3.1).
> **Approval:** None
> **Related:** BI-1.2, BI-2.2, BI-3.2

- **Old "Applies when":** A client's invoice is close to its due date or unpaid.
- **Generated context:** Staff are asking which reminder to send when an invoice is close to or past its due date, such as a polite nudge the day before, a second reminder in the first week overdue, or a formal notice with the statement of account from day 8 to 21. It also covers how to log each reminder and the client's reply, and what to do when a client is on an approved payment plan.

### BI-2.2 Late payment fee — OK

Rule text:

> **Rule:** If a balance is still unpaid more than 21 days after the due date, a late payment fee of 5% per month is applied to the outstanding amount, and it continues each month until the balance is paid in full. The fee is applied by accounts receivable and shown on the next statement of account.
> **Exceptions:** For a client on an approved payment plan, whether the late fee applies is decided by the Centre Manager as part of the plan.
> **Approval:** Waiving or reducing the late fee requires the Centre Manager.
> **Related:** BI-2.1, BI-2.3, BI-3.1

- **Old "Applies when":** A client's balance is more than 21 days overdue.
- **Generated context:** A client's invoice has been unpaid for more than three weeks past the due date and staff want to know whether a late fee gets added, how much it is, and whether it keeps building each month. Also covers requests from a client to have the late fee waived or reduced, and questions about how the fee is applied to clients on a payment plan.

### BI-2.3 Deducting from the security deposit — OK

Rule text:

> **Rule:** When a balance is more than 21 days overdue, the outstanding amount can be deducted from the client's security deposit. The client must then top the deposit back up to its original amount within 7 days of being notified.
> **Exceptions:** None
> **Approval:** Deducting from a deposit requires the Centre Manager.
> **Related:** BI-1.3, BI-2.2, BI-2.4

- **Old "Applies when":** A client's balance is more than 21 days overdue and the deposit is being used to cover it.
- **Generated context:** A client's invoice or balance has been overdue for more than three weeks and someone asks whether the unpaid amount can be taken out of their security deposit, or how the top-up works afterwards. It covers the Centre Manager's decision on deducting from a deposit and the client's obligation to restore it, but not late fees or the final notice step.

### BI-2.4 Final notice — OK

Rule text:

> **Rule:** If the balance is still unpaid after the late fee and deposit steps, send a final notice from the Centre Manager. It states the total due, including late fees, and gives a deadline of 5 business days. It also states that the lease can be terminated if payment is not received. Termination itself follows the termination rules in the offboarding section.
> **Exceptions:** None
> **Approval:** The Centre Manager sends or approves every final notice.
> **Related:** BI-2.2, BI-2.3, BI-3.2

- **Old "Applies when":** A client has not paid despite reminders, the late fee and a deposit deduction.
- **Generated context:** A client still owes money after late fees and a deposit deduction have already been applied, and staff are asking whether to send the final notice or what it must say. It covers the final warning before lease termination, including the 5-business-day deadline and who signs off on it.

### BI-3.1 Payment plans — OK

Rule text:

> **Rule:** A client who cannot pay in full may ask for a payment plan, for example splitting the overdue amount over two or three months. Staff must not agree to a plan or promise one. Pass the request to the Centre Manager, who decides the plan, its dates, and whether late fees apply. Record the approved plan in the collections tracker.
> **Exceptions:** None
> **Approval:** Centre Manager.
> **Related:** BI-2.2, BI-3.2, CO-5.2

- **Old "Applies when":** A client asks to pay in instalments or asks for more time to pay.
- **Generated context:** A client who says they can't pay an overdue balance in full and wants to split it into instalments over a few months, or asks whether a payment plan is possible. Covers what staff should do when such a request comes in, including not promising anything themselves.

### BI-3.2 When to escalate a collections case — OK

Rule text:

> **Rule:** Escalate to the Centre Manager if the client:
> - disputes the invoice amount,
> - asks for a payment plan or an extension, or
> - has not replied after two contact attempts.
> **Exceptions:** If a client says they have already paid but the payment is not on Finance's list of payments received, ask the client for their proof of payment and check with Finance first. Escalate to the Centre Manager only if Finance still cannot find the payment.
> **Approval:** Centre Manager.
> **Related:** BI-2.1, BI-3.1, ON-1.4

- **Old "Applies when":** A collections case is not moving forward through the normal reminders.
- **Generated context:** Covers collections cases where a client disputes an invoice amount, asks for a payment plan or extension, or stops replying after two contact attempts, so staff know when to pass the case to the Centre Manager. Also covers a client who says they have already paid but the payment does not appear on Finance's list, where proof of payment and a Finance check come first.

### TE-1.1 Non-renewal notice — OK

Rule text:

> **Rule:** A client who does not want to renew must give written notice at least 2 months before the lease end date. The client keeps paying rent as normal until the lease ends and leaves on the end date with no penalty. Non-renewal notice is not a way to leave early: a client who wants to leave before the end date is breaking the lease (TE-1.2).
> **Exceptions:** None
> **Approval:** None
> **Related:** TE-1.2, RN-1.1, TE-1.6

- **Old "Applies when":** A client says they will not renew, or asks how much notice they must give.
- **Generated context:** A client asks whether they can end their lease at the expiry date by giving notice, or wants to know how much notice they need to give that they are not renewing. Also covers requests to use non-renewal notice to get out early, which staff need to distinguish from early exit.

### TE-1.2 Leaving before the lease ends — OK

Rule text:

> **Rule:** A client who wants to leave before the lease end date is breaking the lease. Under the lease agreement, they owe the rent for the remainder of the lease. This can be reduced to 2 months' rent, but only with the Centre Manager's approval. Once the early exit is agreed, the client must vacate the space immediately. Staff should explain the terms but must not offer or agree to the reduction themselves.
> **Exceptions:** None
> **Approval:** Reducing the amount to 2 months' rent requires the Centre Manager.
> **Related:** TE-1.1, CO-5.2, TE-1.6

- **Old "Applies when":** A client asks to end their lease early or to leave before the end date.
- **Generated context:** A client asks to move out or end their contract before the lease end date, or wants to know what it costs to break the lease early. Staff are asked how much rent is owed for the rest of the term and whether it can be reduced.

### TE-1.3 Termination for non-payment — OK

Rule text:

> **Rule:** Northgate may terminate a lease when rent remains unpaid more than 21 days after the due date. Termination only follows the full collections process: reminders, the late fee, the deposit deduction and a final notice with a 5-business-day deadline (BI-2.1 to BI-2.4). The Centre Manager decides whether to terminate, after advice from the parent group's legal department. The termination notice is sent only after that approval, and it states that the change in tenancy status will be reflected with the relevant ADGM authorities.
> **Exceptions:** None
> **Approval:** Centre Manager, after legal advice.
> **Related:** BI-2.4, TE-1.5, CO-2.1

- **Old "Applies when":** A client has not paid despite the final notice, or a staff member asks whether a client can be terminated.
- **Generated context:** A client has rent that is more than 21 days overdue and staff want to know whether Northgate can end their lease, or what has to happen before any termination. It also covers questions about the collections steps, who signs off on a termination, and what a termination notice says.

### TE-1.4 Staying after the lease ends — OK

Rule text:

> **Rule:** If a client stays in their office after the lease has ended or been terminated, they are charged rent for each extra day they stay. Inform the Centre Manager as soon as a client has not left on their end date.
> **Exceptions:** None
> **Approval:** None
> **Related:** TE-1.3, TE-1.6

- **Old "Applies when":** A client is still occupying their space after the end date or after termination.
- **Generated context:** A client who has not moved out on their lease end date, or after a lease was terminated, is still in the office and is being charged daily rent. Staff are asked what happens when someone is overstaying, whether they can keep using the space, or who to tell.

### TE-1.5 Lease surrender on the ADGM portal — OK

Rule text:

> **Rule:** When a lease registered on the ADGM real estate portal ends, Northgate submits a surrender request on the portal, and the client must log in and approve it. Until the surrender is approved, the space stays registered under the client and cannot be registered to a new client. Ask the client to approve the request as part of offboarding, and follow up until it is done. If the client does not respond, inform the Centre Manager.
> **Exceptions:** None
> **Approval:** None
> **Related:** TE-1.3, TE-1.6, ON-1.6

- **Old "Applies when":** A registered lease is ending or has been terminated, or a surrender request is waiting for the client.
- **Generated context:** A client's lease has ended and a staff member needs to know whether the space can be given to someone new, or what to do about the ADGM portal surrender request that's still waiting for the client's approval. Covers following up with a departing client who hasn't logged in to approve the surrender, and what to do if they stop responding.

### TE-1.6 Offboarding steps — OK

Rule text:

> **Rule:** When a client leaves:
> - Confirm the final balance with accounts receivable and send the final invoice.
> - Ask the client to approve the lease surrender on the ADGM portal (TE-1.5).
> - Collect all access cards and deactivate them.
> - Disconnect Wi-Fi access and the landline.
> - Remove the office signage.
> - Inspect the office with the client and note any damage.
> - Send the inspection notes to finance, who refund the security deposit minus any unpaid amounts or damages within 30 to 60 days.
> - Move the client's SharePoint folder to the archive and update the CRM.
> **Exceptions:** None
> **Approval:** Deductions from the deposit for damages require the Centre Manager.
> **Related:** TE-1.1, TE-1.2, TE-1.5, BI-1.3

- **Old "Applies when":** A client is leaving at the end of their lease, after an early exit, or after termination.
- **Generated context:** A client has moved out or is moving out and staff need the checklist for closing their account, such as collecting access cards, cutting Wi-Fi and the landline, inspecting the office, or handling the deposit refund. Someone asks what has to be done when a tenant leaves, or who needs to be told about damage found at the end of a tenancy.

### MR-1.1 Booking a meeting room — OK

Rule text:

> **Rule:** Meeting rooms are booked through reception in the booking system. Members' included monthly hours are used first; time beyond that is added to their monthly invoice. Outside guests pay in full when the booking is made, and the booking is only confirmed once payment is received. Room rates are in CO-3.5.
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-3.5, MR-1.2, MR-1.4

- **Old "Applies when":** Someone wants to book a meeting room, or asks how a booking is paid.
- **Generated context:** A member or outside guest wants to book a meeting room, or asks how their booking will be charged, whether it's counted against their included monthly hours, or when it is confirmed. It also covers someone asking how to make a room booking through reception.

### MR-1.2 Choosing the right room — OK

Rule text:

> **Rule:** Book the smallest room that fits the number of people: the Lounge Room for up to 6, meeting rooms 1 to 3 for up to 10, and the Boardroom for up to 20. If that room is taken, offer the next available room that fits. Each room has a fixed setup and seating layout, which cannot be changed for a booking.
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-3.5, MR-1.1

- **Old "Applies when":** A staff member is choosing a room for a booking, the requested room is not available, or a client asks to change a room's layout.
- **Generated context:** A client asks which meeting room suits their group size, or wants a particular room that is already taken for their date. Someone also asks whether the room layout or seating can be changed for their booking.

### MR-1.3 Catering for meetings and events — OK

Rule text:

> **Rule:** Catering is charged per person per day, plus 5% VAT:
> - Lunch and coffee break: AED 230 per person, minimum 10 people
> - Coffee break only: AED 120 per person, minimum 6 people
> - Fewer than 6 people: guests use the café, charged per item consumed and invoiced after the booking
> Drinks in the meeting room are complimentary. Catering is arranged through the Head of Barista at headquarters, who books it with Northgate's catering partners. Confirm every catering detail with the client, and receive payment, at least one week before the booking date. Food is displayed for a maximum of 2 hours, in line with municipality and health and safety rules: once the client confirms the serving time, food is put out for 2 hours and then removed.
> **Exceptions:** None
> **Approval:** Discounts on catering require the Centre Manager.
> **Related:** CO-3.5, MR-1.1, MR-1.6

- **Old "Applies when":** A client asks about food or catering, minimum numbers, or how long food stays out.
- **Generated context:** A client wants food or drinks for a meeting or event, asks what catering costs, or wants to know how many people they need for lunch or a coffee break to qualify. Staff also get questions about how long food can stay out, whether drinks in the meeting room are included, or whether a catering discount is possible.

### MR-1.4 Rescheduling and cancelling bookings — NOTE

Rule text:

> **Rule:** A booking can be cancelled free of charge up to 24 hours before the start time; later cancellations are charged in full. For long-term bookings spread over several months, full payment is required in advance to block the dates, and sessions can only be moved to another date within the same calendar month, subject to availability.
> **Exceptions:** None
> **Approval:** Waiving a cancellation charge requires the Centre Manager.
> **Related:** MR-1.1, CO-5.2

- **Old "Applies when":** A client wants to cancel or move a booking.
- **Generated context:** A client wants to cancel or move a meeting room booking, asking whether they will be charged, how much notice they need to give, or whether they can switch a session to another day. It also covers questions about long-term block bookings spread over several months, including whether sessions can be moved to a different date and whether a late cancellation fee can be waived.
- **Review:** Not flagged: asks "whether they can switch a session to another day" for any booking, while the rule only mentions moving sessions for long-term bookings (same calendar month). It is phrased as a question, not a statement, and the old "Applies when" line also said "cancel or move a booking".

### MR-1.5 Bookings on public holidays — OK

Rule text:

> **Rule:** The centre is not staffed on public holidays, so a booking on a public holiday means bringing in staff and is charged an extra staffing fee, quoted case by case. If a public holiday is announced after a booking was confirmed, inform the client, offer to move the booking, and pass the case to the Centre Manager.
> **Exceptions:** None
> **Approval:** Every public-holiday booking and its staffing fee require the Centre Manager.
> **Related:** CO-1.4, MR-1.4

- **Old "Applies when":** A client wants to book on a public holiday, or a public holiday is announced that falls on an existing booking.
- **Generated context:** A client asks to book a meeting room or event space on a public holiday, or wants to know about the staffing fee for one. Also covers a confirmed booking that now falls on a public holiday announced after the booking was made, and what to tell the client in that case.

### MR-1.6 Events — OK

Rule text:

> **Rule:** The event space holds up to 70 guests and is quoted per event. Agree the setup, timings and catering with the client in writing and collect payment in full at least one week before the event. During business hours, the front desk team supports the event as part of their normal work. If an event runs past 18:00, the Centre Manager must first confirm that team members are willing and able to stay. Staying after hours is charged to the client at AED 135 per hour for each front desk team member and AED 250 per hour for each barista, if one is needed. How quotes and catering costs are calculated is internal and is not discussed with the client.
> **Exceptions:** None
> **Approval:** Event quotes, after-hours cover, and any credit or refund after an event require the Centre Manager.
> **Related:** CO-3.5, MR-1.3, CO-5.2

- **Old "Applies when":** A client is planning or holding an event at Northgate, or an event will run past 18:00.
- **Generated context:** A client wants to book the event space for a party or conference, asks how many guests it fits, or wants to know what the event will cost or when payment is due. Staff also get questions about running past 18:00, whether the front desk team will stay late, or how the after-hours charge works.

### FD-1.1 Visitors — OK

Rule text:

> **Rule:** Visitors get their building pass themselves at the lobby desk downstairs. At Northgate reception, the visitor says who they are visiting and from which company. Reception asks for the visitor's name and who is expecting them, contacts that member to confirm, and asks the visitor to take a seat while the member comes to collect them. Visitors may not walk into the centre on their own.
> **Exceptions:** Day-pass guests check in at reception themselves (CO-3.4).
> **Approval:** None
> **Related:** CO-2.3, FD-1.2

- **Old "Applies when":** A visitor arrives for a member, or a member asks how to bring in a guest.
- **Generated context:** A visitor arrives at the lobby or reception and asks to be let in, or a receptionist needs to know how to check in someone who is coming to see a member or company. It also covers what to do while the visitor waits for the member to come down, including a visitor who tries to walk into the centre without being checked in.

### FD-1.2 Mail and small parcels — OK

Rule text:

> **Rule:** Reception receives mail and small parcels for all clients. When something arrives, email the client to let them know. If the client has an office, place the item inside their office; if not, keep it at reception until they collect it.
> **Exceptions:** Large deliveries such as furniture must be arranged with building management for the service lift (CO-2.3).
> **Approval:** None
> **Related:** FD-1.1, CO-2.3

- **Old "Applies when":** Mail or a parcel arrives for a client, or a client asks about receiving mail.
- **Generated context:** A courier or post arrives for a client and the receptionist needs to know what to do with it, such as whether to put it in the client's office or hold it at the desk and email them. It also covers staff asking about a parcel that has arrived for someone without an office, or a large delivery like furniture that needs a different route.

### FD-1.3 Access cards — OK

Rule text:

> **Rule:** Access cards are prepared during move-in (ON-1.6) or issued when a coworking membership starts. Annual-contract members' cards work 24/7; coworking cards work Monday to Friday, 8:00 to 18:00 only (CO-1.3). A lost card must be reported to reception straight away so it can be deactivated. A replacement card costs AED 150.
> **Exceptions:** A member locked out outside reception hours should call building security (CO-2.3).
> **Approval:** Waiving the replacement fee requires the Centre Manager.
> **Related:** CO-1.3, ON-1.6, TE-1.6

- **Old "Applies when":** A member needs a new card, has lost a card, or their card is not working.
- **Generated context:** A member says they've lost their access card and asks what to do or what it costs to replace, or asks whether their card works at weekends or in the evening. It also covers requests to waive the replacement fee and questions about members locked out outside reception hours.

### FD-1.4 Wi-Fi — OK

Rule text:

> **Rule:** Members get personal Wi-Fi login details, set up by the IT Officer during onboarding. Visitors and day-pass guests use the guest Wi-Fi; the password is available at reception and changes monthly.
> **Exceptions:** Connection problems go to the IT Officer, extension 2730 (CO-5.3).
> **Approval:** None
> **Related:** CO-5.3, ON-1.6

- **Old "Applies when":** Someone asks for Wi-Fi access or has trouble connecting.
- **Generated context:** A member asks for their Wi-Fi login or says they never got their details, or a visitor or day-pass guest asks for the guest Wi-Fi password. It also covers someone reporting that the internet is not connecting for them.

### FD-1.5 Landlines and the call answering package — OK

Rule text:

> **Rule:** A dedicated landline is managed by the member themselves. Reception only answers a member's calls if they have the call answering package, at AED 400 per month. With the package, reception answers the member's line in their company name, takes a message if the member is not available, and sends the message to them by email straight away.
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-3.1, CO-3.6, CO-2.2

- **Old "Applies when":** A member's line rings at reception, a member asks how their calls are handled, or a client asks about having their calls answered.
- **Generated context:** A member asks reception to answer or take messages on their dedicated landline, or a staff member asks whether reception will pick up a member's calls, whether the member has the call answering package, or who looks after the line itself. It covers questions about answering in the company name, taking messages when the member is out, and emailing those messages on.

### FD-1.6 Printing and lost property — OK

Rule text:

> **Rule:** Members can ask reception to print for them, or set up their own printer account. For their own account, share the printer setup link and guide; the member creates their account and gets their own code to print directly from the shared printers. If they need help setting it up, contact the IT Officer (CO-5.3). Printing is charged per page and added to the monthly invoice. Lost property found in the centre is logged at reception and kept for 30 days.
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-3.6, CO-5.3

- **Old "Applies when":** A member asks about printing or setting up printer access, or something has been lost or found in the centre.
- **Generated context:** A member asks reception to print something, or wants to set up their own printer account and needs the setup link or help with it. Also covers questions about how printing is billed, and what to do when someone hands in or asks about lost property found in the centre.

### FA-1.1 Fixing problems inside the centre — FLAG → regenerated

Rule text:

> **Rule:** For problems inside the centre, such as furniture, lights in an office, a door that won't close, or the room temperature, ask the Office Assistant first. If the Office Assistant cannot fix it, report it to building maintenance (CO-2.3). IT problems go to the IT Officer (CO-5.3). Tell the member what has been done and when to expect a fix.
> **Exceptions:** Anything in the washrooms goes straight to building management (CO-2.3).
> **Approval:** None
> **Related:** CO-2.3, CO-5.1, CO-5.3

- **Old "Applies when":** A member reports something broken or not working inside the centre.
- **Generated context:** A member reports a broken chair, a faulty office light, a door that won't close, or a too-hot or too-cold room, and staff need to know where to start. Someone asks who deals with an IT fault inside the centre, or what to do about a washroom problem.
- **Before regeneration:** A member reports a broken chair, a light out in their office, a door that won't close, or a room that's too hot or cold, and staff ask who to tell or what to do next. It also covers IT faults raised by members and washroom problems, which go to building management instead.
- **Review:** Routing error: joins IT faults and washroom problems in one clause "which go to building management". The rule sends IT problems to the IT Officer (CO-5.3); only washrooms go to building management.

### FA-1.2 Cleaning — OK

Rule text:

> **Rule:** An outsourced cleaning company cleans the common areas, meeting rooms and kitchens every working day. Private offices are cleaned after hours by a separate cleaning team. Members who want extra office cleaning can request it at reception at extra cost. Washrooms are cleaned by building management (CO-2.3).
> **Exceptions:** Spills or urgent cleaning: ask the Office Assistant or call reception, who will contact the cleaning team.
> **Approval:** None
> **Related:** CO-5.1, CO-2.3

- **Old "Applies when":** A member asks about cleaning, or an area of the centre needs cleaning.
- **Generated context:** A member asks who cleans the office, kitchen, meeting room or washroom, or wants extra office cleaning or a spill cleaned up quickly. Staff often get questions about when cleaning happens, how to book a bigger clean, or who to call for an urgent mess.

### FA-1.3 After-hours use — OK

Rule text:

> **Rule:** Annual-contract members can use the centre 24/7 with their access card (CO-1.3). Outside reception hours, there is no Northgate staff on site; members use the building's security for urgent issues (CO-2.3). Members must not let other people in on their card after hours, and are advised to make sure their office is closed when they leave.
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-1.3, FD-1.3, FA-1.5

- **Old "Applies when":** A member wants to work outside reception hours, or something happens after hours.
- **Generated context:** Covers questions about using the centre outside reception hours, such as an annual-contract member asking whether they can come in at night or on weekends with their access card, or someone asking who to contact for an urgent issue when no Northgate staff are on site. It also covers requests about letting a friend or colleague in on someone's card after hours, and whether to check that an office is locked when leaving.

### FA-1.4 Kitchen and shared areas — OK

Rule text:

> **Rule:** Members can use the shared kitchens on both floors to store and prepare light food. Food left in the fridge is cleared every Friday afternoon. Shared areas, such as lounges and phone booths, are first come first served and cannot be reserved; phone booths are for calls of up to 30 minutes.
> **Exceptions:** None
> **Approval:** None
> **Related:** FA-1.2

- **Old "Applies when":** A member asks about the kitchen, fridge, lounges or phone booths.
- **Generated context:** Staff get questions from members about using the shared kitchens, such as storing or preparing light food, and about leaving food in the fridge over the week. They also get asked whether lounges or phone booths can be booked in advance, or how long a phone call in a booth is allowed to run.

### FA-1.5 Emergencies — OK

Rule text:

> **Rule:** In a fire alarm or emergency, everyone leaves by the nearest emergency exit, without using the lifts, and goes to the building's assembly point shown on the evacuation plan. During reception hours, front desk staff check that the centre is empty and take the visitor log to the assembly point. Call building security (02 000 3102) for any emergency, then inform the Centre Manager. For medical emergencies, call 998 for an ambulance. A first aid kit is kept at each reception desk.
> **Exceptions:** None
> **Approval:** None
> **Related:** CO-2.3, CO-5.2, FD-1.1

- **Old "Applies when":** There is a fire alarm, a medical emergency, or any other emergency in the centre.
- **Generated context:** A fire alarm goes off, someone reports smoke or a medical emergency, or a member asks what to do in an evacuation, including which exit to use, whether to take the lift, and where to meet. It also covers front desk staff asking about checking the centre is empty, who to call and in what order, and where the first aid kit is.

### CM-1.1 Compliance roles at Northgate — OK

Rule text:

> **Rule:** Northgate's Compliance Officer is the registered MLRO (Money Laundering Reporting Officer) for the centre, with a Deputy MLRO who covers when they are absent. The Compliance Officer reviews every new client and every renewal, and decides whether Northgate can work with them. Front-desk staff collect and check KYC documents for completeness, but they do not screen or approve clients themselves.
> **Exceptions:** None
> **Approval:** None
> **Related:** ON-1.2, ON-1.3, CM-1.2, CO-5.1

- **Old "Applies when":** Someone asks who handles compliance, who approves new clients, or who to contact about a KYC question.
- **Generated context:** A client asks who at Northgate signs off on their account, or whether a receptionist can approve them after collecting their documents. Staff ask who covers for the Compliance Officer when they are away, or whether they can screen or clear a new client or renewal themselves.

### CM-1.2 Who needs KYC — OK

Rule text:

> **Rule:** Every client on an annual contract goes through KYC before a lease is sent: the company, its shareholders, its directors, its ultimate beneficial owners and the authorised signatory. Use the standard KYC document list in SharePoint and the KYC form (ON-1.2). Monthly coworking members only need a passport or Emirates ID and the membership form; day-pass guests only need photo ID.
> **Exceptions:** None
> **Approval:** None
> **Related:** ON-1.2, CO-4.1, CM-1.1

- **Old "Applies when":** Someone asks which clients need KYC or what documents to collect.
- **Generated context:** Staff asking which clients need KYC checks before a lease goes out, such as whether a new annual-contract company's shareholders, directors, beneficial owners or signatory must be covered, or what a monthly coworking member or day-pass guest has to provide. It covers which parties and documents apply to each type of client, not how to handle a client who refuses to share documents.

### CM-1.3 Clients who don't want to share documents — OK

Rule text:

> **Rule:** Some clients are reluctant to share certain documents. Explain that the documents are required by Northgate's KYC obligations under ADGM rules, that they are used only for this internal check, and that they are stored securely. Do not drop a requirement or accept a substitute document yourself; pass the case to the Compliance Officer, who decides whether an alternative is acceptable. Never promise to delete a client's KYC documents, because Northgate must keep them for the period required by anti-money-laundering rules.
> **Exceptions:** None
> **Approval:** Compliance Officer.
> **Related:** CM-1.1, CM-1.5, ON-1.3

- **Old "Applies when":** A client refuses or hesitates to provide a KYC document, or asks what happens to their documents.
- **Generated context:** A client pushes back on handing over a KYC document, or asks whether a document can be swapped for another one or deleted afterwards. Someone at the front desk wants to know what to say to a reluctant client, or whether they can accept an alternative themselves.

### CM-1.4 Expired documents and renewals — OK

Rule text:

> **Rule:** Client documents such as trade licences, passports and Emirates IDs expire. At every renewal, the Compliance Officer reviews the client's folder (RN-1.6). If a staff member notices an expired document at any other time, request an updated copy from the client, save it in the client's SharePoint folder, and inform the Compliance Officer.
> **Exceptions:** None
> **Approval:** None
> **Related:** RN-1.6, CM-1.1

- **Old "Applies when":** A client's licence or ID has expired, or a renewal is coming up.
- **Generated context:** A client's trade licence, passport or Emirates ID has run out, or a staff member spots an expired document in a client's file outside of a renewal. It covers what to do next: asking the client for a fresh copy, filing it, and telling the Compliance Officer, and it also covers renewal reviews.

### CM-1.5 Keeping client information confidential — OK

Rule text:

> **Rule:** KYC documents and client information are stored only in the client's SharePoint folder. Do not save them on personal devices, send them to personal email accounts, or share them with anyone outside the people who need them for their job. Never share one client's details, such as their company name, office number or contact details, with another client or a visitor.
> **Exceptions:** Confirming to a visitor that a member is expecting them is allowed (FD-1.1).
> **Approval:** None
> **Related:** CM-1.3, FD-1.1, ON-1.3

- **Old "Applies when":** A staff member handles client documents or is asked for information about a client.
- **Generated context:** Staff ask where KYC documents and client information may be saved, whether they can email or store them on a personal phone or laptop, and whether they can share a client's company name, office number or contact details with another client or a visitor. It also covers a visitor asking whether a member is expecting them, which staff may confirm.

### AP-1.1 Money decisions that need the Centre Manager — OK

Rule text:

> **Rule:** Staff always follow the standard rules first: list prices, the standard deposit, the late fee, charges and payment dates as written in the handbook. Only an exception to those rules needs the Centre Manager's approval, before it is agreed, offered or promised to the client. Exceptions include:
> - Any discount: on rent (RN-1.5), in a proposal (SL-1.3), on room bookings (CO-3.5) or on catering (MR-1.3)
> - Waiving or reducing the late fee (BI-2.2)
> - A deposit lower than two months' rent (BI-1.3)
> - Deducting from a deposit, for unpaid rent (BI-2.3) or damages (TE-1.6)
> - A payment plan or extension (BI-3.1)
> - Waiving an access card replacement fee (FD-1.3), a cancellation charge (MR-1.4) or the IT setup charge (CO-5.3)
> - Paying an agent commission (SL-1.5)
> - Any credit or refund after an event (MR-1.6)
> **Exceptions:** None
> **Approval:** Centre Manager.
> **Related:** CO-5.2, AP-1.2, AP-1.4

- **Old "Applies when":** A client asks for anything involving money that isn't the standard price, or a staff member is unsure whether they can agree to it.
- **Generated context:** A client wants a discount, a waived late fee or cancellation charge, a smaller deposit, a payment plan or extension, or a refund after an event, and asks whether staff can agree to it. Someone asks whether they can deduct unpaid rent or damages from a deposit, waive an access card or IT setup fee, or pay an agent commission.

### AP-1.2 Contract and client decisions that need the Centre Manager — FLAG → regenerated

Rule text:

> **Rule:** These decisions are made by the Centre Manager:
> - Renewal prices and increases (RN-1.2, RN-1.6)
> - Flexible terms to keep an at-risk client (RN-1.4)
> - Reducing an early-exit amount to 2 months' rent (TE-1.2)
> - Terminating a lease for non-payment, after legal advice (TE-1.3)
> - Sending a final notice (BI-2.4)
> - Reassigning a client in onboarding to another staff member (ON-1.1)
> - Event quotes, and staff staying after 18:00 for an event (MR-1.6)
> - Bookings on public holidays and their staffing fee (MR-1.5)
> Requests for a lease longer than one year go to the Centre Manager and senior management (RN-1.3).
> **Exceptions:** None
> **Approval:** Centre Manager; senior management for leases longer than one year.
> **Related:** CO-5.2, AP-1.1, AP-1.3

- **Old "Applies when":** A staff member needs to know who decides on a contract, a renewal, a termination or an event.
- **Generated context:** A client asks about renewal prices or a rent increase, wants flexible terms to keep them from leaving, or wants their early-exit amount cut. Staff may also be asked about ending a lease over non-payment, sending a final notice, moving an onboarding client to a different staff member, event quotes, staying late for an event, public holiday bookings, or leases longer than one year.
- **Before regeneration:** Staff are asked whether a client can get a renewal price or increase, flexible terms to keep them from leaving, or a lower early-exit amount. Other questions cover ending a lease for non-payment, sending a final notice, moving an onboarding client to another staff member, event quotes, staying late for an event, booking the building on a public holiday, or requesting a lease longer than one year.
- **Review:** Scope error: "booking the building on a public holiday". The rule (MR-1.5) covers meeting room and event bookings on public holidays, not the building.

### AP-1.3 Decisions that need the Compliance Officer — OK

Rule text:

> **Rule:** The Compliance Officer decides:
> - Whether a new client is approved after KYC review (ON-1.3)
> - Whether a renewing client is cleared (RN-1.6)
> - Whether an alternative to a required KYC document is acceptable (CM-1.3)
> No lease or renewal agreement is sent until the Compliance Officer has cleared the client.
> **Exceptions:** None
> **Approval:** Compliance Officer.
> **Related:** CM-1.1, ON-1.3, RN-1.6

- **Old "Applies when":** A staff member needs to know who approves a client, or whether a compliance decision is needed.
- **Generated context:** A client has passed or is waiting on KYC checks, and a staff member asks whether they are approved, cleared to renew, or can be sent a lease or renewal agreement. It also covers someone asking whether a different document can be accepted in place of a required KYC document.

### AP-1.4 When a decision isn't listed — OK

Rule text:

> **Rule:** If a request involves money, a change to a contract, or anything a staff member is unsure about, and it is not covered by AP-1.1 to AP-1.3, treat it as needing the Centre Manager's approval. Do not agree to it or promise it to the client until the Centre Manager has decided.
> **Exceptions:** In an emergency, call building security first (CO-2.3), then inform the Centre Manager.
> **Approval:** Centre Manager.
> **Related:** CO-5.2, AP-1.1, AP-1.2

- **Old "Applies when":** A staff member isn't sure whether they can agree to something.
- **Generated context:** A client asks for something involving money or a contract change that isn't on the listed exception or decision lists, or a staff member is unsure whether they can agree to a request on the spot. It covers the fallback case: what to do when nobody has written down a specific answer, and whether staff can promise anything to the client in the meantime.
