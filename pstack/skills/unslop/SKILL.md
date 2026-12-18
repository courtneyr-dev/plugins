---
name: unslop
description: "Use on any prose before it ships, or when Courtney says 'unslop', 'cut the AI tells', or 'does this read as AI'. Removes AI vocabulary, filler, and mannered phrasing. Prompts and system prompts go to prompt-engineering."
---

# Unslop

Edit text to remove AI patterns. Scan for the patterns below, then rewrite. Preserve meaning and match the intended tone.

When asked to review rather than rewrite, return one line per rule below that the text breaks, by rule number: ⚠ one or two, ✗ three or more, with the worst instance quoted. Say ✓ none found when no rule fires. Follow with a "What's working" line naming what already reads as human, so a rewrite keeps it.

Rule numbers are stable ids that other skills cite. A removed rule leaves a gap. Rule 7 is the only copy of the AI-word list: other skills cite it by number.

A rule fires on the text, not on the writer. Fixing the phrase is not enough: when a rule flags an unsupported claim, supply the fact or delete the sentence. These are not tells, so don't flag them: perfect grammar, formal register, a transition word that rule 7 doesn't ban, plain "there is" or "has", mixed casual and formal tone. Source for rules 34 to 44 and 46: Wikipedia "Signs of AI writing", revision 1392052166 (2026-12-17). Run `python3 -I scripts/check_mechanical.py --target plain|markdown|commit FILE` and include its hits in a review; it checks rules 13, 19, 40, 41 and 42 without a model.

3. No trailing "-ing" phrases that add no fact ("highlighting...", "ensuring...").
5. No vague attributions ("experts believe"). Name the source or delete.
7. No AI vocabulary. Flag one word from the house ban list: delve, utilize, leverage (as a verb), synergy, paradigm, seamless, myriad, furthermore, moreover, additionally, subsequently, consequently. Flag the rest only in a cluster of three or more in one passage: align with, bolstered, boasts, crucial, deep dive, emphasizing, endur(ing), enhance, foster, garner, highlight (as a verb), interplay, intricate, landscape, meticulous, nestled, pivotal, robust, showcase, tapestry, testament, underscore (as a verb), valuable, vibrant. The source says these cluster and its word list is unreliable, so one of the second group alone passes. A literal use (an underscore character) passes.
8. Say "is" or "has", not "serves as", "stands as", "boasts", "features", "marks", "functions as", "represents", "offers", "forms", "constitutes", "acts as", "comprises", "embodies", or "refers to" in a sentence that defines its own topic. "Has been featured" is fine.
9. No "not just X, but Y", "not only X but also Y", "it's not X, it's Y", "X is not Y but Z", or "no X, no Y, just Z". State the point. A correction of something the reader said or believes, with the fact that corrects it, passes.
10. Don't force ideas into threes. A list of three real, distinct items passes; flag three items that restate one point, or threes in most sentences.
11. One name per thing. Repeat it. An appositive that defines a term once ("coordinators, the team leads") passes.
12. No "from X to Y" unless X and Y sit on a real scale.
13. No em dashes, en dashes, or hyphens used as dashes, and no parentheses in their place. Use a period or a comma. This is house style, not an AI test: newer models avoid em dashes, so a text without them proves nothing.
14. A colon goes before a list or an example, never mid-sentence as a connector.
15. Don't bold every proper noun or acronym.
16. No bold label and colon that restates its line ("**Performance:** Performance improved..."). A bold lead-in that ends in a period and adds new detail is fine.
17. Sentence case headings.
18. No decorative emojis.
19. Straight quotes.
20. No chatbot phrases ("I hope this helps!", "Let me know if...").
22. No praise or agreement openers. Respond directly.
23. Cut filler. "In order to" becomes "to". Delete "it is important to note that".
24. One hedge at most: "may".
25. No generic conclusions. State specific plans or facts.
26. No abstract metaphor nouns: substrate, wedge, vector, nexus, primitive, harness, surface, scaffolding, paradigm, ratchet, north star, flywheel. Use the concrete word.
27. Say what it does, not how it feels. Name the mechanism or the number. Cut a sentence that could appear unchanged in another project's docs.
28. One idea per sentence. Split a sentence the reader has to reread. Flag a sentence that stacks three or more relative clauses (which, that, where, when), each adding a separate event or fact. A long sentence where every clause supports one claim, or defines one term, passes.
29. Active voice. Name the actor unless it is unknown or doesn't matter.
30. Cut adverbs or use a stronger verb. Give the number.
31. Use the plain word: "use", not "utilize" or "leverage".
32. No metaphor, aphorism, personified code, or figurative verb where a literal phrase exists.
33. Write whole sentences with their articles and verbs. Spell out arrows and abbreviations; standard units (ms, GB) and size tags ([PNG, 80 KB]) pass. A caption or label fragment that names its subject passes; clipped notes in running prose ("cfg", "svc", "rm cache") do not. Rules 32 and 33 are house style: they fire on human prose by design.
34. No contrast against a view nobody holds: "Y rather than X", "should be treated as X rather than Y", "does not by itself establish", "should not be confused with", "should be distinguished from". Keep it when you can name who believes the other side, or when the same sentence or the next supplies the fact that separates the two ("not a sample, so they can't show how often"). The fact is a number, a name, a mechanism or a consequence. Naming the opposite in general terms ("rather than competition", "rather than permissive recovery", "not a finish line") is not a fact. A bare contrast with no distinguishing fact fails. A choice between two real options ("use A rather than B") passes. Otherwise state Y.
35. No "associated with", "connected with", "connected to", "in connection with", or "in association with" in place of the fact. Say who did what. A literal link ("connected to the network") passes.
36. No outline-style endings: "Despite these challenges", "faces several challenges", "Future outlook", a closing line like "what comes next" or "looking ahead" with no date or plan, or a heading such as "Awards and recognition", "Honors and awards", "Recognition" or "Challenges and legacy" over a paragraph that names no award, year or body. Name the challenge and the plan, with a number or a date.
37. No significance padding: "set the stage for", "indelible mark", "has shaped conversations about", "reflects a broader trend", "plays a role in the ecosystem", "forms part of the wider history". Give the date, number, or change, or delete the sentence.
38. No source padding: naming outlet types ("trade publications", "independent coverage"), "maintains a strong digital presence", "his website identifies him as", "is listed in", "frequently mentioned", "media outlets have noted". Say what the source says, or cut it.
39. No source-gap hedging that ends in a guess: "not widely documented", "based on the available information", "in the provided sources", then "likely" or "probably". Say what you checked and what you couldn't find, or delete the guess.
40. No Markdown in a plain-text target (Slack, Docs, email, classic editor): asterisk bold, "#" headings, "---" dividers, [text](url) links, code fences. In any target: no "oaicite" or "contentReference", no "utm_source=chatgpt.com", "utm_source=openai", "utm_source=copilot.com", or "referrer=grok.com" in a URL, and no citation markers such as 【4:2†source】, [oai_citation:0…] or (source: turn1view0). Script-checked.
41. No unfilled placeholders: "2026-XX-XX", "INSERT_SOURCE_URL", bracketed template text such as "[Your Name]" or "[Describe the change]", or example.com subpages such as "example.com/source1". Script-checked. A value in instructions that tells the reader to replace it ("Replace [your-site-url] with your domain"), or a bracketed slot inside a quoted template clause, passes; the script skips lines with replace, swap or set-to wording.
42. Applies only to a cited DOI, ISBN, URL or book. Every such citation resolves: the DOI opens the cited paper, the ISBN checksum passes, the link loads, a book citation behind a specific claim gives a page. ISBN and URL shape are script-checked; run `python3 -I scripts/check_citations.py FILE` for DOI and link resolution.
43. No canned assurances in commit or PR text: "ensure compliance with", "while preserving the original", "per reviewer feedback", "improved clarity and consistency", "added sourced", "added verified details", "with independent reliable sources", and lines about what the change left alone ("left X unchanged", "did not modify Y"). Several assurances stacked in one message is the stronger sign. Name the file and the behavior that changed.
44. No section summaries that repeat the section ("In summary", "In conclusion", "Overall," when the sentence adds no fact the section lacks), and no knowledge-cutoff or model-identity phrases ("as of my last knowledge update", "as an AI language model").
45. No source identification as filler (Wikipedia "Undue emphasis on identification by primary or tertiary sources", r1390338269). Fires when a sentence cites the subject's own listing, profile, registry entry, vendor page, filing, roadmap, bio or dashboard only to establish that the thing exists or what it is, and the source supports no claim beyond that: "The vendor's pricing page lists X as a managed storage service", "their registry entry identifies Northwind as an LLC", "the project's profile describes Tidepool as a toolkit", "his website identifies him as". Passes when the sentence reports a specific fact from the source (a number, date, version, quoted wording) the reader may need to check, or when the source is the point (a bio that says where she publishes her talks). Test: what claim does the source support? If only that the subject exists, state the fact without the source or cut the sentence. Script: `source_identifies` catches "<source> identifies/describes/lists/records/confirms <X> as a/an/the".
46. No drafting notes left in shipped text, in the body or in an HTML or code comment (Wikipedia "Editing instructions/annotations in HTML comments", r1392052166): "Verify X before publishing", "Check this before submitting", "Editor note:", "Drafting note:", "once confirmed", "after the draft is accepted", "source audit". Do the check and state its result, or move the open item to the tracker.
