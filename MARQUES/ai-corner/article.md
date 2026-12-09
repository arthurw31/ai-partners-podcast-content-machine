# Article de blog GEO d'un épisode AI Corner (méthode)

Étape du workflow général (Arthur, 08/12/2026 : « rajoute la création d'article dans le workflow général, et on supprimera
ensuite le skill pour ne pas faire un doublon. Il faut qu'à chaque fois, ce soit un article en français et en anglais »).
Cette page remplace le skill `podcast-to-article:podcast-transcript-article` : la méthode ci-dessous (en anglais, telle
qu'elle a été validée sur l'article Coty) en est la copie, avec les règles propres au dépôt qui suivent.

## Règles du dépôt (priment sur la méthode)

1. **Toujours DEUX articles : français ET anglais**, écrits chacun dans sa langue (pas une traduction mot à mot), même
   structure, mêmes H2, même FAQ. Ne pas demander la langue à l'étape du plan.
2. **Source unique = la transcription** de l'épisode (`travail/transcript.json`, noms corrigés). Aucun chiffre ni lien externe.
3. **Fichiers** dans `EPISODES/<marque>/<épisode>/travail/article/` :
   `plan.md` (mots-clés, carte des thèmes, 7 H2, FAQ, écartés, noms corrigés, à confirmer) -> STOP, validation de l'équipe ;
   puis `article_FR.md`, `article_EN.md`, `paquet_publication.md` (H1, title ≤ 60, meta ≤ 155, slug, JSON-LD, prompt de
   couverture (voir 5), tableau de vérification des faits, « à confirmer avant publication »).
   `livraison` les copie dans `LIVRABLES/7_article_blog/` (et signale s'il manque une langue).
4. **Webflow** : après validation du texte, créer l'article EN BROUILLON (`isDraft: true`, jamais publié par Claude) dans la
   collection Blog (`69dd73b0c6885044642d76a0`) : version anglaise dans la langue principale, puis variante française
   (même `id`, `cmsLocaleIds` = `6a1bafec5999bd42268aed01`). Mêmes champs que l'article Coty (name, slug, short-description = H1,
   sub-heading = chapeau, reading-time, author / author-name Thomas Spitz, catégorie AI PODCAST, main-content en HTML riche
   avec la vidéo YouTube intégrée, meta-title, meta-description, schema-json-ld, dates). Liens internes FR en `/fr/…`.
5. **Couverture de l'article, pour CHAQUE langue (FR ET EN)**, juste après l'écriture de l'article dans le CMS (Arthur et Mohamed,
   09/12/2026 : « je veux bien que tu crées à chaque fois l'image et que tu la mettes sur Webflow ; refais ce modèle depuis le
   dépôt ») : `python -m clipper.article_cover --episode E<n>` refait le modèle Canva « AI PARTNERS - ARTICLE TEMPLATE »
   (DAHKrayXrYY, jamais modifié) dans le dépôt : fond `assets/article/fond_couverture_article.png` + titre de l'article (H1 sans
   l'année, ou ligne « | Titre de couverture | fr | en | » du paquet) en Inter SemiBold blanc, contrôle qu'il tient sans déborder,
   1920 × 1080, écrit DIRECTEMENT en WebP (`travail/article/couverture/<slug>-fr.webp` et `-en.webp`, plus de JPG ni de conversion
   CloudConvert / Zapier). Regarder `couverture/planche.jpg`, puis dans Webflow : téléverser chaque WebP (asset), remplir
   `main-image-image-field` de la langue (EN = langue principale, FR = `6a1bafec5999bd42268aed01`) avec l'URL et le texte
   alternatif « <titre> - AI Partners » (`couverture/alt.txt`). NE PAS changer le statut brouillon / publié ni publier le site.
6. **L'équipe complète dans Webflow puis publie** : liens des shorts (bloc « L'épisode en 60 secondes »),
   date de publication, accord de l'invité sur les chiffres de son entreprise.
7. Ponctuation : jamais de tiret cadratin ; en français, espace insécable avant « : ; ? ! » et à l'intérieur des « ».
8. Modèles : `references/article_E23_coty.md` (article publié, ce qui a été gardé / coupé) et l'article E24
   (`EPISODES/ai-corner/E24_shana-inch_elevenlabs/travail/article/`, FR + EN).

---

# Podcast transcript → AI Partners article

**Input:** the raw transcript of an AI Corner episode (Thomas Spitz, CEO of AI Partners, with a guest), the YouTube link, and if available the shorts links.
**Output:** two articles, French and English, in the exact format of the validated reference, `references/article_E23_coty.md`. Read that file before writing anything. It holds the published article in full, its metadata and a map of what was kept, merged, cut and corrected from the transcript.

**The article covers the most discussed themes of the episode, and above all the discussions between Thomas and the guest:** where one reacts to the other, adds a field example, nuances or disagrees. It reads as a conversation, not a profile of the guest.

**The transcript is the only source.** Every claim, number, example and opinion comes from what the guest or Thomas said. No outside statistics, no external links. SEO keywords are used only to reformulate (headings, capsules, FAQ, metadata) around what people search for: they change the words, never the facts. The only links allowed are the episode, AI Partners internal pages and the booking link.

Workflow: **Read → SEO keywords → Outline (stop for approval) → Draft → Fact-check → Package.**

---

## Step 1: Read the transcript (no stop)

1. **Clean it.** YouTube captions mangle names. Fix them and keep a list of every fix and every name you are unsure of. Never guess a spelling silently. Typical fixes from past episodes: Coti → Coty, Comestas → Comestaz, LIA / Lia / l'ail → l'IA, Data NI / Data NAI → Data & AI, E board / highboards → AI Board, circo → Circle, Hub Spock → hub-and-spoke, domain honorer → domain owner, Azure Fundry → Azure AI Foundry, Open AIC → OpenAI, des Corner → AI Corner.
2. **Theme map with weight.** Split the episode into themes in order, as a table: theme · what is said · who says it · share of the transcript (count the words or minutes spent on it, as a %) · exchange? (yes if Thomas and the guest actually discuss it together: a question that gets a developed answer, a reaction, a nuance, a disagreement, a shared example). The article covers the **most discussed themes**: the ones with the biggest share and the ones with a real exchange. A theme mentioned in passing (under ~3% and no exchange) goes to the drop list, even if it sounds interesting.
3. **Exchanges inventory.** List every moment where the two speakers build on each other, with the two sides in one line each: what Thomas says or asks, what the guest answers or adds, and where they land. These are the heart of the article. Types to look for:
   - **Agreement + addition:** Thomas confirms with his own field example or client story (Coty: 3,000 agents → Thomas's client with "no one knows who gave me this agent").
   - **Nuance or disagreement:** they frame the same idea differently, then converge (Coty: architect vs translator → "bilingual architect").
   - **Reframing question:** Thomas names what the guest described, the guest confirms or corrects (Coty: "bottom-up then top-down, is that it?" → "yes, and the exploration phase was needed to find the profiles").
   - **Parallel:** Thomas compares with another era or tool, the guest develops (Coty: digital marketing 2010-2015 → adtech/martech "×5, ×10, ×100").
4. **Spine and thesis.** Write in one sentence the single story the episode tells (Coty: listen → experiment → structure → take back control top-down). Find the guest's own phrase for it. That phrase usually becomes the H1 hook (Coty: « passer de l'ère de l'expérimentation à l'ère de l'impact » → "From Experimentation to Impact").
5. **Insight inventory:** every number, concrete example, named program or body and metaphor, with the speaker. These become the material of each section.
6. **Drop list:** what will not make the article: the teaser at the start, the host's long questions, asides that don't serve the spine (Coty: Microsoft's market share, the 20,000 models in Foundry, vibe coding, a book recommendation, "next episode"), and anything you can't attribute or verify (a quote whose author's name is garbled becomes "a line that goes around").

## Step 2: SEO keywords (no stop, goes into the outline)

The episode is about one subject, but the guest names it in their own words. This step finds the words people actually search for, so the article can be reformulated around them. **Keywords change the wording, never the content:** every fact still comes from the transcript.

1. **Candidates from the transcript.** From the spine and the heaviest themes, list 8-15 generic search phrases a CDO, Head of AI or HR/L&D lead would type, in English and French (Coty: AI governance / gouvernance IA, AI center of excellence, AI operating model, hub and spoke model, AI governance committee, AI adoption in large companies, head of AI / chief AI officer, AI agent governance). Never the guest's or company's name as the primary keyword.
2. **Check them** with DataForSEO if it is connected (`kw_data_google_ads_search_volume`, `dataforseo_labs_bulk_keyword_difficulty`; United States/en for EN, France/fr for FR): volume and difficulty for each. Report "no data", never 0. If DataForSEO isn't available, pick by judgment and say the volumes are unmeasured. This is a check on wording only: nothing from it goes into the article as a source.
3. **Relevance test: 100% from the content.** Before looking at volumes, drop every candidate the episode doesn't really cover. A keyword passes only if all of these hold:
   - It names a theme from the theme map that is among the most discussed, not something mentioned in passing.
   - Someone who searches it would get their answer from the article, built only from the transcript. If answering it would need outside facts, drop it.
   - The guest and Thomas would recognise it as what they were talking about.
   Never pick a keyword for its volume if it fails this test, even if it's close to the topic (Coty: "AI regulation" or "EU AI Act" have volume but the episode doesn't discuss them; "Microsoft Copilot review" is mentioned but isn't what the episode is about). If no candidate with volume passes, keep the closest relevant one and say its volume is low.
4. **Choose:**
   - **Primary keyword:** the phrase that best names what the episode is mostly about, with real volume and a difficulty the site can reach (Coty: "AI governance" / « gouvernance IA »). Prefer a broad, clear topic over a narrow one if the episode really covers it.
   - **4-6 secondary keywords**, each matched to the H2 or FAQ that covers it (Coty: hub and spoke → H2 3, AI governance committee → FAQ 3, AI agent governance → H2 4, chief AI officer → H2 6).
5. **Translate the guest's vocabulary into search vocabulary.** Make a short table: what they said → the searched term to use in headings and capsules, keeping their own term in the body where it names their thing (Coty: "Hub Spock / organisation distribuée" → hub-and-spoke model; "AI Board + Data & AI Circle" → AI governance bodies / AI governance committee; "head of AI, architecte" → who should lead AI transformation; "passer de l'expérimentation à l'impact" stays as the hook next to "AI governance").

## Step 3: Outline. STOP for approval

Propose:
- **The keyword table** from Step 2 (phrase, volume, difficulty, where it goes) with the recommended primary and secondaries, and the vocabulary table.
- **H1:** `[Primary keyword]: [guest's thesis phrase] in a [type of company] (YEAR)`. Use next year's date from mid-November on.
- **Dek (one line under the H1):** the hard facts of the story, then "[Company]'s experience." (Coty: "3,000 agents, a central hub, two governance bodies and an agenda owned by the business: Coty's experience.")
- **The theme map table** (with the weights and exchanges) so the user sees why these themes were chosen and what was dropped.
- **7 H2s** (6-8 max), each phrased as the question a reader would type, one per major theme. For each, give: the one-sentence answer, the theme's share of the episode, the transcript material that feeds it, and **the exchange it carries** (Thomas says… / guest says… / where they land). Every H2 carries an exchange when the episode has one on that theme; if a theme has none, say so in the outline.
  - Group by **theme**, not by timestamp. Follow the arc of the story: start with the problem or context, go through what they did, end on what comes next. Merge small themes (Coty: licences + Supercharge with AI + AI charter = one H2; Microsoft + "too many tools" = one H2). The guest's closing view becomes the last H2, not a separate conclusion.
- **4 FAQ questions** (see Step 4).
- **Slug:** French keyword + company, no year (Coty: `gouvernance-ia-experimentation-impact-coty`).
- **Language:** always both, French and English, each written natively with the same structure (repo rule 1).
- **Names list and figures** for the user to confirm (spellings, guest-company figures like licence counts or number of agents).

Show the outline in the reply and **wait for "ok" / "validé"** before drafting.

## Step 4: Draft

Structure, in this order (see the reference for the exact feel):

1. **H1** and **dek**.
2. **Intro, 3 short paragraphs (~120 words), no numbers:**
   - P1: the reader's situation in plain terms, ending on why it becomes a leadership issue. ("In a large group, AI rarely comes in through a single door…")
   - P2: "In this episode of the [AI Corner podcast](https://podcast.ausha.co/ai-partners-podcast), Thomas Spitz, CEO of [AI Partners](https://weareaipartners.com/), talks with [Guest], [role] at [Company], [one-line description of the company]." Then the guest's goal in one line, in their words.
   - P3: the whole story in one sentence with 3-4 verbs. ("He explains how Coty listened before buying, let its teams experiment, built a hub-and-spoke organization, then took back control…")
   - Then the link line: "Watch the episode on YouTube (in French)" → the episode URL.
3. **Shorts block:** `<h3>The episode in 60 seconds</h3>`, one line "Key moments from the conversation with [Company], in short format.", 1-3 links `https://youtube.com/shorts/<ID>`, then "See more on YouTube" → `https://www.youtube.com/@Weareaipartners/shorts`. If the user hasn't given shorts links, leave `[SHORTS LINKS]` and say so.
4. **7 H2 sections, 120-150 words each, 2-3 paragraphs:**
   - **Capsule first.** The first sentence answers the H2 on its own, short and plain, often a fragment: "Because supply arrives before demand." / "Give the tool to people who ask for it." / "When initiatives multiply faster than you can maintain them." / "People and processes."
   - Then the guest's story: what they did, with the number or example from the transcript, attributed by full name the first time in the section ("Nicolas Comestaz puts the technical share of the role at around 30 to 40%").
   - **Reported speech, not quotation marks.** Translate and tighten what the guest said, and attribute it: "his message to the teams was clear: this is a sellers' market", "sums up this first period in two words: controlled bottom-up", "In Nicolas Comestaz's words, the transformation has moved from…". At most one short quoted phrase in the whole article.
   - **The exchange**, usually the last paragraph of the section: the article is a conversation, not a profile of the guest. Write both sides and where they land: Thomas's client story (always anonymised: "at a client we recently worked with"), his nuance or disagreement and how they converge (Coty: "Thomas Spitz prefers the image of the translator… Both land on a role that also owns the overall vision."), his parallel or reframing and the guest's answer, or what AI Partners is building ("The Content Factory we're building…"). Write it as "Thomas Spitz…" or with "we". Never give Thomas a view he didn't express, and never turn a question he asked into an opinion.
   - **Internal links:** 3-5 in the body, inline on the concept the paragraph names (shadow AI, AI operator, AI agent governance, agentic organization…). Only to live pages: check `https://weareaipartners.com/sitemap.xml` (or the blog list). If no page exists, write `[INTERNAL LINK: anchor → topic]`.
   - End the last H2 on Thomas's or the guest's forward line, linked to a relevant page (Coty: "That's the path to an agentic organization.").
5. **CTA paragraph** (one paragraph, no heading): "Structuring [topic] is the work of our [AI First Organization](https://weareaipartners.com/ai-first-organization) engagement. We train teams through [AI Academy](https://weareaipartners.com/ai-academy) and put agents into production with [AI Factory](https://weareaipartners.com/ai-factory). [Book a 30-minute call](https://calendar.google.com/calendar/u/0/appointments/schedules/AcZssZ0_yeSZr-eANdqFosuQLg2jE2smXxRU-eIMCXBA0WC3CynV7uSHwNeGX8FK-0MHDtpLcNiC4f9_) and we'll map your first three AI use cases." Lead with the offer that fits the topic (FR: `/fr/...` URLs).
6. **FAQ, 4 questions, 2-sentence answers, answered from the podcast:**
   - Q1 is always "Who is [Guest]?" (role, what the function does, prior background mentioned in the episode).
   - Q2: "What is [primary keyword] in a company?" (definition with an angle from the episode).
   - Q3: a how-to on the topic ("How do you set up an AI governance committee?"), answered with the guest's model.
   - Q4: a debate question ("Who should own AI governance: IT or the business?"), answered with the guest's model.
   - FAQ questions don't repeat an H2.

**No** closing summary, no "Key takeaways" box, no table, no "Sources" block, no related-articles section (the template adds one).

### Keyword placement (natural, never stuffed)

- **Primary keyword** in: the H1 (first words), the title tag, the meta description, the slug, the last sentence of intro P1 (Coty: "That's when AI governance becomes a leadership issue."), at least one H2, FAQ Q2 ("What is [keyword] in a company?") and the CTA ("Structuring AI organization and governance…"). In the body, 4-6 times in total, plus close variants (govern AI, governance bodies, AI agent governance).
- **Each secondary keyword** in the H2 or FAQ question it was matched to in Step 2, and in that section's capsule.
- Headings and capsules use the **search vocabulary**; the body keeps the guest's own terms for their own things (Supercharge with AI, AI Board, Data & AI Circle), introduced with the searched term ("Two bodies keep it running… the AI Board").
- If a keyword doesn't fit a sentence naturally, leave it out. Readability first.

**Length:** about 1,150-1,250 words of article text (reference: 1,182 words, 7 sections of 124-150 words, 7-minute read). Never above ~1,400. Count before delivering.

### Voice (AI Partners)

- Calm, factual, journalistic. Short sentences. The guest is the hero; AI Partners appears through Thomas and "we", never "AI Partners helps…".
- Reader: CDO, Head of AI, CMO or HR/L&D lead in a large company. Outcome and example first, method second.
- AI Partners advises, trains and builds agents. Never call it a "consulting firm" / "cabinet de conseil".
- Never name an AI Partners client; Thomas's client stories stay anonymous. The guest's company is named as the guest's employer.
- Never invent a number, quote, example or anecdote. Hedge as the speaker did ("around 1,000", "more than 3,000").
- Banned EN: unlock, leverage (verb), delve, harness, landscape, seamless, robust, transformative, cutting-edge, empower, deep dive, paradigm shift, game changer. Banned FR: révolutionnaire, incontournable, à l'ère de, dans un monde où, libérer le potentiel, au cœur de, plus que jamais.
- No not-X-but-Y lines, no one-line punchline closers, no staged openers ("Here's the thing:"), one em dash per paragraph at most.
- French: non-breaking space before : ; ? ! and inside « », `30 %`, decimal comma.

## Step 5: Fact-check (before delivering)

Table under the draft: every number, name, attributed opinion and example → the transcript passage it comes from → supported / drifted / unsupported. Check that each opinion is attributed to the right speaker (guest vs Thomas). Check keywords: primary keyword in H1, title tag, meta, slug, intro, one H2, FAQ and CTA; each secondary in its matched heading. Check coverage: the most discussed themes of the theme map are all in the article, and the exchanges from the inventory each appear in their section. Fix or remove anything drifted or unsupported. Remove any link that isn't the episode, a live AI Partners page or the booking link. Then a final pass on the voice rules.

## Step 6: Publish package

Deliver the draft in an editable doc, followed by:
1. **Title tag** ≤ 60 characters (the H1 shortened if needed, keep the year).
2. **Meta description** ≤ 155 characters: the facts of the story + "how [Company] [does X]… told by its [role]". (Coty: "Licences, training, hub and spoke, an AI Board: how Coty structures AI governance after 3,000 agents, told by its VP of Data & AI.")
3. **Slug** (no year).
4. **Schema**, one JSON-LD block: `BlogPosting` (headline, description, inLanguage, datePublished, author Thomas Spitz CEO of AI Partners, articleSection, keywords = primary + secondaries, about = the guest's company) + `FAQPage` built from the 4 FAQ answers + `BreadcrumbList` (Home › Blog › article).
5. **Cover image prompt** (16:9, AI Partners art direction if the `aip-da` skill is available).
6. **To confirm:** caption-corrected names and the guest-company figures that need the guest's approval.

Then offer the LinkedIn post (`linkedin-article-post`) and, if the user wants, creating the item in Webflow as a draft.
