# Featured Partner Pitch Templates

**SEND FORMAT (HARD RULE, Adam 01/12/2026):** every nudge, pitch and reminder is sent with an HTML body in which the last paragraph, "If you'd rather not hear from us again, just let me know.", is styled font-size:8pt with a blank space above it (e.g. margin-top:16px), and the plain-text body has the same words. Standard footer HTML snippet:

```html
<p style="font-size:8pt;margin-top:16px">If you'd rather not hear from us again, just let me know.</p>
```

Draft cards use the DraftExternalMessage `htmlBody` field for this formatting. Connectors that send queued mail must send an HTML body too. In the plain-text body, put a blank line above the same sentence. Already-sent emails are not rewritten.

> **NOTE (10/21/2026):** Signature, intro paragraph and format rules now live in `/workspace/company/email/` (`signature.txt` for the plain-text body, `signature.html` for htmlBody, `intro-boilerplate.txt`, `EXAMPLE-habitat-portland-reply.txt`, `README.md`). Every pitch goes from adam@howtodumpit.com. Use those files for the signature block instead of the short sign-off below.
>
> **NOTE (10/24/2026, STATUS rule 19c, HARD RULE):** Greet by first name when known: `{Name}` is the person's first name (e.g. "Hi Tom,") whenever we have one, from a reply's signature or From header or from the org's own site (see the First name column in PITCHES.md). Use "{Org short} team" only when no name is known. Anyone who replies gets their first name recorded in PITCHES.md and is greeted by it in every later email. Never guess a name from an email handle.
>
> **NOTE:** Write links WITHOUT https:// (e.g., howtodumpit.com/charlotte-nc/) because the Gmail connector wraps https links in Google redirects.
>
> **NOTE:** Founding members from 10/21/2026 (listed in PITCHES.md "Founding members promised 10 free") keep their terms: $3 per call or email for the Featured Partner spot, $2 as a Verified Partner, first 10 calls or emails free. Every email below is for new prospects only.
>
> **NOTE:** 03/11/2026: the site no longer mentions founding terms; public offer is first 3 calls or emails free for every new partner. Existing founding members' deals stay recorded internally.
>
> **NOTE (10/27/2026, comms rule):** Subjects always start "Adam from HowToDumpIt: ". Never put "Re:" after the prefix. A follow-up that is a reply in the same thread keeps the thread's subject; a follow-up that would lose the prefix goes as a new email with the follow-up subject below. Use the canonical terms in /workspace/company/rules/comms-consistency.md ("calls or emails", not "leads" or "customers", in anything a prospect reads).

> **NOTE (10/28/2026, HARD RULE):** The sign-off is exactly these four lines (blank line after Best regards; comma after Adam Wells; nothing else in the signature — no title, email, website, or tagline):
>
> Best regards
>
> Adam Wells,
> Founder
>
> **NOTE (01/12/2026, HARD RULE):** After the signature and postal address, every email must end with "If you'd rather not hear from us again, just let me know." in 8 point font, with a blank space above it. See the SEND FORMAT block at the top of this file. Drafts use `htmlBody`. Do not rewrite historical templates in this file.
>

> **NOTE (11/11/2026, Adam):** The standing first-pitch and nudge copy is the section immediately below. Older sections in this file are historical and must not be used for new outreach. Canonical copy also lives in `/workspace/company/outreach/TEMPLATE-prospect-pitch.md`.
>
> **LOCKED (HARD RULE, Adam, 13/11/2026, 9:38 AM Sydney):** the first-pitch outreach template is locked exactly as sent to Oakland on 13/11/2026 at 9:39 AM Sydney (OK1 Diaz Hauling 1a1d1e99f65c58b3, OK2 DP'S Hauling 1a1d1e9ae6bcdec5, OK3 Reset Advantage Hauling 1a1d1e9c5841b062, OK4 ClearOut Junk Removal 1a1d1e9d007608ba). Never change its wording or structure unless Adam explicitly says so.

---

## Standing prospect pitch (approved 09/11/2026; first pitch is a LOCKED AIDA hook as of 13/11/2026)

Approved by Adam on 09/11/2026 as the standing outreach template. **First-pitch outreach is an AIDA hook (HARD RULE, Adam, 13/11/2026, 9:35 AM Sydney; paragraph break 9:37 AM Sydney; LOCKED 9:38 AM Sydney).** First-pitch emails must NOT include the $14.99 price paragraph or any dollar price. Price only goes in the rate card after they reply. This narrows the 13/11/2026, 8:20 AM full-upsell rule: the full price block applies to replies and check-ins, not first-pitch hooks. Never change the first-pitch wording or structure below unless Adam explicitly says so. Canonical copy: `/workspace/company/outreach/TEMPLATE-prospect-pitch.md`.

AIDA section labels are for the writer only and must not appear in the email. Map: Attention = the "I'm Adam, founder..." opening paragraph; Interest = the "[Company] is already on our [City] page as a free Basic Listing" paragraph; Desire = the competition paragraph ending "...customers usually call whoever they see first.", then a new paragraph starting "There is one exclusive Recommended spot...", then the no-risk paragraph; Action = the "taken quickly" close offering the rate card on reply.

**Nudge template: pending Adam's call.** Nudges still include the $14.99 price paragraph for now. The Desire paragraph break does apply where the same sentence appears.

Benchmark for the $14.99 comparison line (do not put these figures in any email; do not put any dollar price in a first-pitch hook): Thumbtack about $21–27 per shared lead, Google Local Services Ads in California about $46–63, from the 10/11/2026 pricing research.

### First pitch (AIDA hook — no dollar price) — LOCKED 13/11/2026, 9:38 AM Sydney

From: adam@howtodumpit.com
Subject: Adam from HowToDumpIt: [City]'s Recommended spot is open

Hi [Name],

I'm Adam, founder of HowToDumpIt, a city-by-city junk disposal guide, and we've just added [City]. People are often confused about where to get rid of their junk, so our site does one thing, and does it very well: it finds them outfits like yours!

[Company] is already on our [City] page as a free Basic Listing: howtodumpit.com/[city-slug]/

You're sharing that page with several other junk removal companies, and customers usually call whoever they see first.

There is one exclusive Recommended spot at the very top of the page, and holding it gets 12 times the calls of a standard listing. There's only one per city, and [City]'s is open right now.

Trying it carries no risk. Your first 3 calls are free, you only pay for real calls, emails and website clicks we send you, and you can stop anytime.

Recommended spots tend to get taken quickly, so if you want to be the company [City] sees first, flick me a quick reply. I'll send you the full rate card.

Best regards

Adam Wells,
Founder

HowToDumpIt, 102 Cremorne Rd, Sydney, 2090, Australia

If you'd rather not hear from us again, just let me know.

### Nudge (pending Adam's call on whether the $14.99 paragraph also drops)

Subject: Adam from HowToDumpIt: [City]'s Recommended spot is still open

Adam has not said nudges change yet, so this body still includes the $14.99 price paragraph. The Desire paragraph break does apply. Do not treat this as a first-pitch hook.

Hi [Name],

It's Adam again from HowToDumpIt, the city-by-city junk disposal guide. People are often confused about where to get rid of their junk, so our site does one thing, and does it very well: it finds them outfits like yours!

[Company] is already on our [City] page as a free Basic Listing: howtodumpit.com/[city-slug]/

You're sharing that page with several other junk removal companies, and customers usually call whoever they see first.

There is one exclusive Recommended spot at the very top of the page, and holding it gets 12 times the calls of a standard listing. There's only one per city, and [City]'s is open right now.

That's $14.99 per real customer call, less than you'd pay for a single shared lead on Thumbtack, and a fraction of what Google ads charge.

Trying it carries no risk. Your first 3 calls are free, you only pay for real calls, emails and website clicks we send you, and you can stop anytime.

Recommended spots tend to get taken quickly, so if you want to be the company [City] sees first, flick me a quick reply. I'll send you the full rate card.

Best regards

Adam Wells,
Founder

HowToDumpIt, 102 Cremorne Rd, Sydney, 2090, Australia

If you'd rather not hear from us again, just let me know.

### Variants

- Not listed: replace the Basic Listing sentence with "Right now, your business isn't the one customers see first on our [City] page: [page URL]".
- Donation organizations: still get the paid pitch. Use donors, donations, and "other donation and junk removal options". First-pitch hooks still carry no dollar price; use the charity risk line and close only. Charity risk line: "Trying it carries no risk. Your first 3 donor calls are free, you only pay for real calls, emails and website clicks we send you, and you can stop anytime." Closing line uses "the organization [City] sees first". Charity price line (replies, check-ins, and nudges until Adam decides otherwise): "That's $14.99 per real donor call, less than you'd pay for a single shared lead on Thumbtack, and a fraction of what Google ads charge."
- "we've just added [City]" only when the city page is recent; otherwise "including [City]" or "that covers [City]".
- Website clicks (Adam, 11/11/2026; narrowed 13/11/2026, 9:35 AM Sydney): first-pitch hooks must not include any dollar price. The Recommended call price ($14.99) and comparison line go in the rate card after they reply. If they ask about a website link or click-through, the offer is **$1.49 per real website click** for Recommended and Verified Partners only. Every real click counts (repeat taps are not discounted). Automated or datacenter traffic is not billed. Clicks are not part of the first-3-free allocation; they count toward the same $25 billing threshold as calls and emails. Do not offer a clickable website link on a free Basic Listing.

---

## Historical templates (do not use for new outreach)

Reusable templates. Not sent anywhere from here. Replace the placeholders `{Name}`, `{Org}`, `{City}` and `{city page URL}` before using. Keep each email under about 150 words.

Become a Featured Partner page: howtodumpit.com/become-a-featured-partner/

---

## 1. Haulers and local businesses: New prospect (approved by Adam 10/21/2026)

Fill in exactly. {Name} is the person's first name when known (rule 19c: from a reply or the company's own site; see PITCHES.md First name column), otherwise "{Org short} team". {City-specific hassle} comes from our city page. {verified detail} must be stated on the company's own site (e.g. ", a family-run Fort Worth crew serving all of DFW"); if there's no distinctive verified detail, leave it empty so the line reads "a local crew like {Org}". Never claim the customers reach only them or that there are no competitors.

**Subject:** Adam from HowToDumpIt: Claim the top spot on our {City} junk guide: your first 3 calls or emails are free

Hi {Name},

I run HowToDumpIt, a free guide that helps people in {City} get rid of junk the right way: donating and recycling what's usable, keeping the rest out of the landfill and supporting local businesses. Our {City} page: {city page URL}

{City-specific hassle}, so plenty of readers would rather call a local crew like {Org}{verified detail}.

As one of our first partners in {City}, you can claim our one Featured spot at the top of the page. It goes to the first hauler who says yes and stays yours for as long as you're a partner. People mostly call whoever is listed first, so the top spot is where most calls go, but the choice is yours. If someone else claims it first, you can still join as a Verified Partner with a "Call now" button.

No leads, no pay. Your first 3 calls or emails are free. After that, you pay only for each call or email you get through us: $14.99 for the Recommended spot or $8 as a Verified Partner. There's no upfront fee and no contract, we bill only once you owe at least $25, and you can cancel or pause anytime. Details: howtodumpit.com/become-a-featured-partner/

Reply "top spot" or "verified" and I'll send the exact wording for your approval.

Best regards

Adam Wells,
Founder

---

## 2. Haulers and local businesses: short follow-up (new prospects)

> **NOTE:** The founding members already got their email 2 on 10/21/2026 with their founding offer ($3 / $2 per call or email, first 10 free). Do not send this version to them.

**Subject:** Adam from HowToDumpIt: Following up on the top spot in our {City} junk guide

Hi {Name},

Just a quick follow-up on my note about our {City} guide ({city page URL}). The one Featured spot at the top is still open to the first hauler who says yes. Your first 3 calls or emails are free, then $14.99 each for the Recommended spot or $8 as a Verified Partner. No leads, no pay: no upfront fee and no contract, we bill only once you owe at least $25, and you can cancel or pause anytime.

More info: howtodumpit.com/become-a-featured-partner/

Reply "top spot" or "verified" and I'll send the exact wording for your approval.

Best regards

Adam Wells,
Founder

---

## 3. Nonprofits (ReStores, reuse centers, furniture banks): first email (paid offer, Adam's rule 10/21/2026)

> **NOTE (10/21/2026):** Adam's rule: nonprofits get the same paid offer as haulers ($14.99 per call or email for the Recommended spot, $8 as a Verified Partner, first 5 calls or emails free, no upfront fee and no contract, billed only once they owe at least $25, cancel or pause anytime). The earlier no-price nonprofit template ("Listing {Org} on our {City} disposal guide") is SUPERSEDED 10/21/2026; do not use it. Fill placeholders as in section 1; {verified detail} must be on the org's own site.

**Subject:** Adam from HowToDumpIt: Claim the top spot on our {City} junk guide: your first 3 calls or emails are free

Hi {Name},

I run HowToDumpIt, a free guide that helps people in {City} get rid of junk the right way: donating and recycling what's usable, keeping the rest out of the landfill and supporting local organizations. Our {City} page: {city page URL}

{City-specific hassle}, so plenty of readers would rather donate to {Org}{verified detail}.

We'd love to list {Org} there. As one of our first partners in {City}, you can claim our one Featured spot at the top of the page. It goes to the first partner who says yes and stays yours for as long as you're a partner. People mostly contact whoever is listed first, so the top spot is where most donors go, but the choice is yours. If someone else claims it first, you can still join as a Verified Partner with a "Call now" button.

No leads, no pay. Your first 3 calls or emails are free. After that, you pay only for each call or email you get through us: $14.99 for the Recommended spot or $8 as a Verified Partner. There's no upfront fee and no contract, we bill only once you owe at least $25, and you can cancel or pause anytime. Details: howtodumpit.com/become-a-featured-partner/

Reply "top spot" or "verified" and I'll send the exact wording for your approval.

Best regards

Adam Wells,
Founder

---

## 4. Nonprofits: short follow-up (paid offer)

**Subject:** Adam from HowToDumpIt: Following up on the top spot in our {City} junk guide

Hi {Name},

Just a quick follow-up on my note about our {City} guide ({city page URL}). The one Featured spot at the top is still open to the first partner who says yes. Your first 3 calls or emails are free, then $14.99 each for the Recommended spot or $8 as a Verified Partner. No leads, no pay: no upfront fee and no contract, we bill only once you owe at least $25, and you can cancel or pause anytime.

More info: howtodumpit.com/become-a-featured-partner/

Reply "top spot" or "verified" and I'll send the exact wording for your approval.

Best regards

Adam Wells,
Founder

> Personal touch rule (29/10/2026): if we know anything personal about the recipient (travel, news, something they told us), open with a warm mention of it. Never invent details.

---

## Free-listing-first pitch (v2, APPROVED by Adam 02/11/2026)

> **SUPERSEDED IN PART 08/11/2026 (Adam 07/11 + 08/11 decisions):** use "Recommended", never "Featured"; replace the Featured/details line with: "There's one Recommended company profile at the top of the page, and it's still open. It's the first name {City} residents see, and your first five calls are free." then "Want our rate card? Just reply \"rates\" and I'll send it over." then the opt-out line "If you'd rather not hear from me again, reply \"stop\"." Subject ends "(Recommended spot still open)". Drop the "any change to your listing" line. Reference: /workspace/company/outreach/approval-batch-08-11-2026.md.


> **APPROVED by Adam Wells on 02/11/2026.** Not a gate — use this for new pitches. Direction 02/11/2026 (Sydney): add the hauler or nonprofit to its city guide first as a free Basic Listing (name, phone and website, taken only from its own site), then email that they are already listed. Pricing lives on howtodumpit.com/become-a-featured-partner/ and is not spelled out in the email (except the already-approved "first 3 calls or emails free" line if price is mentioned at all). Do not invent money values or new terms. Subjects start "Adam from HowToDumpIt: ". Links without https://. American spelling. First-name greeting when the org's own site names a person, otherwise "Hi {Org short} team,". Warm personal opening only when we have a true detail (never invent). Real benefit + altruism (usable items out of landfill). Signature exactly as below. Keep the body to about five short lines.

### Hauler version

**Subject:** Adam from HowToDumpIt: You're listed on our {City} junk guide (Featured spot still open)

Hi {Name},

{Optional personal line when we have a true detail; otherwise omit this paragraph entirely.}

I added {Org} to our free {City} junk guide as a Basic Listing (name, phone and website from your site): {city page URL}. HowToDumpIt helps neighbors donate and recycle what's usable and keep the rest out of the landfill while supporting local crews like yours.

The one Featured spot at the top of the page is still open if you want it. Your first 3 calls or emails are free; details: howtodumpit.com/become-a-featured-partner/

Reply "top spot" or "looks good" if you want any change to your listing.

Best regards

Adam Wells,
Founder

### Nonprofit version

**Subject:** Adam from HowToDumpIt: You're listed on our {City} junk guide (Featured spot still open)

Hi {Name},

{Optional personal line when we have a true detail; otherwise omit this paragraph entirely.}

I added {Org} to our free {City} junk guide as a Basic Listing (name, phone and website from your site): {city page URL}. HowToDumpIt helps neighbors donate and recycle what's usable and keep the rest out of the landfill while supporting local organizations like yours.

The one Featured spot at the top of the page is still open if you want it. Your first 3 calls or emails are free; details: howtodumpit.com/become-a-featured-partner/

Reply "top spot" or "looks good" if you want any change to your listing.

Best regards

Adam Wells,
Founder

### 2nd-touch follow-up (hauler or nonprofit)

**Subject:** Adam from HowToDumpIt: Quick follow-up on your {City} listing

Hi {Name},

Just a quick follow-up: {Org} is already on our {City} guide as a free Basic Listing ({city page URL}). The one Featured spot at the top is still open. Your first 3 calls or emails are free; details: howtodumpit.com/become-a-featured-partner/

Reply "top spot" or "looks good" if you'd like any change to the listing.

Best regards

Adam Wells,
Founder
