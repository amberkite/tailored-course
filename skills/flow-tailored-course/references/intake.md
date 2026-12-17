# Intake dialogue - six blocks, then a validated recap

Read at step 0. Nothing is produced before the user says yes to the recap.

## 1. Rules of the dialogue

- Ask in the user's language, detected from their first message: the French column below for a
  French speaker, the English column for an English speaker, a faithful translation for any other
  language. Never ask in English because these instructions are in English.
- **At most 4 questions per turn.** Each question offers options and marks a default.
  Use a structured question tool when the client has one; otherwise a numbered list the
  user can answer with "1b, 2a...".
- **Every question is a multiple choice (QCM).** Lettered options, one marked recommended, "I don't
  know" always, and "Other: ..." when the list cannot be complete. A question whose answer is a name
  or a date (A3, C2) is the only free one; for the others (B2, D1, D3, E1, E2) propose the likely
  answers as options, drawn from the document, the programme or the answers already given.
- Skip a question the user already answered (a document dropped answers most of block B).
- **F4 and F5, the style, are not part of the intake**: the style is a form of output, chosen once the
  content exists, at step 8 of `SKILL.md` (ADR 0006). They keep their ids and their table row below,
  and are always shown and answered there, even when the brief already names a skin.
- "I don't know" or no answer becomes **"to complete"** in the recap. Never guess, never
  fill from stereotypes about an age or a job.
- **Show the question and its options only.** The English and French columns and the options are the
  words to show. Everything else in this file (notes in parentheses, the text under a table, words
  such as "default", "offer" or "diagnosis") is an instruction to you: never copy it into a question.
- Reading needs (dyslexia, low vision) are never asked. The style question (F4 + F5) says that the user
  may mention one; take it into account only when the user does.
- Say once, at the start, where the learner's details stay, as it is true where you run: on this
  machine (a local agent), in this conversation and its working files (a cloud session or a chat), and
  in the Atelier's database when the Atelier is used. Never say "this machine" in a cloud session.
  They are never sent to an outside service.
- Suggested turn plan: **turn 1 = the subject first** (B1, B2: the information that orients everything
  else) and the age (A2); turn 2 = the rest of blocks A and B (plus the validation of the
  notion list and the prerequisites, B4 and B5, once steps 1 and 1b have found them); turn 3 = blocks C and D; turn 4 = block E;
  turn 5 = F1; turn 6 = F6 (the outputs), with F3 when the cards are chosen (it sets the deck's
  format); turn 7 = recap. How the course is read (F2) and the style (F4 and F5) come later, at
  step 8, once the content is written: they change the layout, not the content.

### How to talk

Every message to the user, in the conversation and in the Atelier, follows three rules:

- **Minto pyramid.** The answer, the result or the ask comes first, in one sentence. Then the reasons,
  grouped: two to four groups, each with its own heading or first words.
- **MECE.** The groups do not overlap (mutually exclusive) and together cover the subject (collectively
  exhaustive). A recap, a list of options or a list of findings is checked against both.
- **ASD-STE100** (Simplified Technical English; in French, the same rules applied to French). One
  idea per sentence. At most 20 words in an instruction, 25 in a description. The active voice. The
  imperative for an instruction ("Choose a style."). One word for one meaning, the same word every time
  (style, skin, Dossier, step). No idiom, no metaphor, no unexplained abbreviation.

## 2. The six blocks (one piece of information, one block)

| Block | The question it settles |
|---|---|
| A. For whom | who reads the course? |
| B. What | which subject, in which framework? |
| C. Why, by when | which goal, which deadline? |
| D. Starting point | what is already stuck, what is already mastered? |
| E. Who the learner is | what makes them move forward? |
| F. How | in which conditions, with which outputs? |

## 3. The questions, with options and defaults

### A. For whom
| # | English | French | Options (default in bold) |
|---|---|---|---|
| A2 | How old is the learner? | Quel âge a l'apprenant ? | 8-11; **12-15**; 16-18; adult |
| A3 | First name or nickname to use in the course (optional)? | Un prénom ou un pseudonyme pour le cours (facultatif) ? | free text; **none** |
| A4 | Course language and form of address? | Langue du cours et adresse ? | French "tu"; French "vous"; English; default: **user's language, "tu" for a minor, "vous" for an adult**; "vous" also goes into the HTML pages (`"address": "vous"`, `optional-outputs.md`) |

### B. What
| # | English | French | Options |
|---|---|---|---|
| B1 | Where does the subject come from: a course document (course, syllabus, guide, regulation extract) or the subject's name? **One or the other**: with a document, B2 is not asked, the agent reads the subject, level and chapters in it. | D'où vient le sujet : un document de cours (cours, syllabus, référentiel, extrait de règlement) ou le nom de la matière ? **L'un ou l'autre** : avec un document, B2 n'est pas posée, l'agent lit la matière, le niveau et les chapitres dedans. | **a document, here it is**; the subject's name |
| B2 | If no document: country, school system and track, school year? (school) | Sans document : pays, système et filière, année ? (scolaire) | free text; "to complete" |
| B3 | If no document: framework, body, edition, certification targeted? (professional) | Sans document : référentiel, organisme, édition, certification visée ? (pro) | e.g. the CEFR B2 descriptors and the exam body; a first-aid certificate syllabus; the driving theory test; a cloud certification exam guide; a method's founding book |
| B4 | (after step 1) Here is the list of notions I found, with sources. Keep, remove, add? | Voici la liste des notions trouvée, avec ses sources. On garde, on retire, on ajoute ? | **keep as is**; edit |
| B4 bis | (only when more than 7 notions) The list holds <N> notions; a course works best with 3 to 7. What do we do? | La liste compte <N> notions ; un cours marche mieux avec 3 à 7. Que fait-on ? | split into <k> courses of 3 to 7 notions; group close notions into 7 at most; one longer course (less depth, more pages); "I don't know". Recommend from C2 and C3 (SKILL.md step 1) |
| B5 | (after step 1b) Here are the prerequisites from earlier years or levels, with sources. The course will test them first and add a catch-up page and cards for each. Keep, remove, add? | Voici les prérequis des années ou niveaux antérieurs, avec leurs sources. Le cours les teste d'abord et ajoute pour chacun une page de rattrapage et des cartes. On garde, on retire, on ajoute ? | **keep as is**; edit; none (the learner masters them) |

### C. Why, by when
| # | English | French | Options |
|---|---|---|---|
| C1 | What is the goal? | Quel est le but ? | catch up; **prepare a test or exam**; pass a certification; grow at work |
| C2 | When is the test or the deadline? | Quand a lieu l'interro ou l'échéance ? | a date; **none** |
| C3 | How much time per week can the learner give? | Combien de temps par semaine l'apprenant peut-il y consacrer ? | 30 min; **1 h**; 2 h; more |

### D. Starting point
| # | English | French | Options |
|---|---|---|---|
| D1 | Which notions or types of errors are known to cause trouble? | Quelles notions ou quels types d'erreurs posent déjà problème ? | free text; **"to complete"** (the entry quiz will show) |
| D2 | Do you have a failed test, homework or draft to share? | Avez-vous une interro ratée, un devoir ou un brouillon à partager ? | file; **no** |
| D3 | What is already mastered? | Qu'est-ce qui est déjà maîtrisé ? | free text; "to complete" |
| D5 | Were there periods without lessons (strike, illness, change of school)? | Y a-t-il eu des périodes sans cours (grève, maladie, changement d'école) ? | **none**; a few weeks; a term or more; "I don't know". If yes, ask which notions were missed (options from the programme): they become prerequisites to test |
| D4 | Where is the learner today in this subject? | Où en est l'apprenant aujourd'hui dans cette matière ? | at ease; **it just passes**; struggling; "I don't know". "Struggling" makes the style recommendation larger and more spaced; never write it on the course (`course-structure.md` §1) |

### E. Who the learner is
| # | English | French | Options |
|---|---|---|---|
| E1 to F1 | **Options follow the audience (A2)**: `templates/intake.json`, key `audience` of E1, E2 and F1, gives the label, suggestions and options for children, teenagers and adults (an adult is asked what the course should bring, and is accompanied by a trainer or a manager, not a parent). | | |
| E1 | What does the learner love (hobbies, sports, games, animals, jobs, series)? | Qu'est-ce que l'apprenant aime (loisirs, sports, jeux, animaux, métiers, séries) ? | free text, ranked |
| E2 | What do they want to become or achieve (dream, personal or professional goal)? | Que veut-il devenir ou réussir (rêve, objectif personnel ou professionnel) ? | free text; "to complete" |
| E4 | Humour in the course? | De l'humour dans le cours ? | **yes, a little**; no |

### F. How
| # | English | French | Options |
|---|---|---|---|
| F1 | Does someone accompany the learner? It adds one box for that person in section 0; the rest of the course speaks to the learner. | Quelqu'un accompagne-t-il l'apprenant ? Cela ajoute un encadré pour cette personne en section 0 ; le reste du cours parle à l'apprenant. | **nobody**; a parent or tutor; a trainer; a manager or mentor; "I don't know" |
| F2 | Printed or on screen? | Imprimé ou à l'écran ? | **printed**; printed in black and white; screen; both |
| F3 | Which device for the cards? The deck file is imported with Anki on a computer first, then synced to the phone. | Quel appareil pour les cartes ? Le fichier du paquet s'importe d'abord avec Anki sur ordinateur, puis se synchronise sur le téléphone. | **computer** (Anki, free); Android (AnkiDroid, free); iPhone or iPad (AnkiMobile app, paid; or AnkiWeb in the browser, free); paper (Leitner box) |
| F4 + F5 | Which style for the course? A reading need (dyslexia, low vision)? Say it here if you wish: the style takes it into account. (one question: the four styles of `templates/<lang>.json`, key `styles`, each with its one-line description, then "adjust a setting") | Quel style pour le cours ? Un besoin de lecture (dyslexie, basse vision) ? Dites-le ici si vous le souhaitez : le style en tiendra compte. | Standard; Airy; B&W condensed; Encyclopedia; **the style `styles.py --recommend` names** marked as recommended (see below), or "custom, after <style>" with the settings that differ |
| F6 | Which outputs? | Quelles sorties ? | **course PDF + Anki deck + mock exam (recommended minimum)**; plus NotebookLM sources; plus HTML practice; plus "Explore" simulations (notions whose parameters vary); plus video storyboards and slideshows |

**F4 and F5, the style, are always asked**, at step 8 once the content is written, in a turn of their
own, even when the user said "you decide" for the rest: the look and the page are what the learner
holds in hand, and other agents tend to skip them. Their exact wording, in English and in French, is
in SKILL.md step 8. The renderers
enforce it: a source whose header has neither `skin:` nor `profile:` is refused (exit 2) unless
`--defaults` is given. A style sets the skin and the four layout settings at once (`styles.py --list`):

| Style | Skin | Support | Size | Density | Writing zones |
|---|---|---|---|---|---|
| Standard (`standard`) | basic | paper A4 | 10.5 | standard | normal |
| Airy (`aere`) | clean | paper A4 | 12 | airy | normal |
| B&W condensed (`nb-condense`) | encre | paper A4 | 10 | compact | small |
| Encyclopedia (`encyclopedie`) | encyclo (Times, dropped capitals) | paper A4 | 12 | standard | normal |

The tablet is a setting (support `tablet`), not a style. With nothing particular, the recommendation
is Standard; for a child, a struggling or a dyslexic reader it raises the size (13 or 14 pt) and is
shown as "custom, after <style>".

**The recommendation (Goldilocks: a recommendation and a few steps, never a cockpit).** Compute it
from the answers already given:
```bash
python3 "$SKILL_DIR/scripts/styles.py" --recommend "age=<A2>,struggling=<yes|no>,dyslexia=<yes|no>,reading=<paper|tablet>,bw=<yes|no>" --lang <fr|en>
```
`struggling=yes` when D4 is "struggling" or the user describes a reader in difficulty; `dyslexia=yes` (dyslexia or low vision) only when the user says so, never inferred;
`reading` from F2 (screen: `tablet`); `bw` from F2 (printed in black and white); `review=yes` for a
quick revision of a course already followed. Leave out what is unknown: never guess. The
recommendation is `layout.py --recommend`, unchanged (`eco`, 10.5 pt, compact, when nothing points
elsewhere; `print.md` §0), named after the closest style: when it differs from every style, it is
"custom, after <style>" with the settings that differ. Show the label, then each setting that differs
with its reason (`reasons`, one sentence each, sourced in `print.md` §0 and §3 to §5); the user keeps
it, picks another style, or adjusts a setting (skin, support, size, density, writing zones), which
gives "custom, after <style>". Never propose Standard, B&W condensed, `eco` or a size under 12 pt for a child or
teenager who struggles, a dyslexic or low-vision reader, or with the skin `lisible`: the readability
rules are required there (`print.md` §0), and the renderers advise against it, with a warning
(`advice:`), but render it if the user keeps it. B&W condensed has small writing zones, not none: the
engine has no "no lines" setting.

The choice becomes the header lines of `styles.py --header <style> [--set size=12,...]` (`skin:`,
`profile:` the nearest profile, then each setting that differs from it) in the header of `course.md`
and of the mock-exam sources (or the options `--skin`, `--profile`, `--size`... at render time), and
the `"skin"` key of `practice.json` and `simulation.json`. For a long course, offer the layout explorer
before printing (SKILL.md step 8). For a long course printed for a confident adult who wants to keep
12 pt, offer `density: dense` (never for a child, a struggling or a dyslexic reader; `print.md` §5).

Course size: deduced from C3 and the notion list (3 to 7 notions); more than 7: B4 bis.

## 4. The recap (one page, then wait for "yes")

The recap says the cost before the user says yes: the time, and that the production uses many tokens
(on a paid plan or an API key, that is money). Scale the measured figure to the course asked: a short
course without helper agents costs much less.

English template:
```
TAILORED COURSE - RECAP
For: <learner, age, language, address>
Subject: <subject> - source: <document | official programme, URL, consulted on date>
Notions (in order): 1 ... 2 ... 3 ...
Prerequisites (tested first, catch-up page each): ... - source: <programme or framework section>
Goal and deadline: <goal> - <date or none> - <time per week>
Starting point: level <at ease/it just passes/struggling> ; gaps <...> ; mastered <...> ; draft <yes/no>
Learner: interests <...> ; goal <...> ; inspiration <...> ; humour <yes/no>
Conditions: accompanied by <nobody/parent/trainer/mentor> ; <print/screen> ; cards on <device>
Outputs: <course PDF, deck, mock exam, options>
Cost: about <N> minutes of work and a large number of tokens (measured: a 75-page course, 5 helper agents, about 1.4 million tokens and 30 minutes)
To complete: <fields>
Privacy: these details stay <on this machine | in this conversation and its files>; exports carry the course only.
  (with the Atelier: the intake is kept in your Atelier's database (claude.ai); the reading needs are
  not written there, only the style is; exports carry the course only.)
Shall I produce this course? (yes / change ...)
```

French template:
```
COURS SUR MESURE - RÉCAPITULATIF
Pour : <apprenant, âge, langue, adresse>
Matière : <matière> - source : <document | programme officiel, URL, consulté le>
Notions (dans l'ordre) : 1 ... 2 ... 3 ...
Prérequis (testés d'abord, une page de rattrapage chacun) : ... - source : <section du programme ou du référentiel>
But et échéance : <but> - <date ou aucune> - <temps par semaine>
Point de départ : niveau <à l'aise/ça passe juste/en difficulté> ; lacunes <...> ; acquis <...> ; brouillon <oui/non>
Apprenant : centres d'intérêt <...> ; objectif <...> ; inspiration <...> ; humour <oui/non>
Conditions : accompagné par <personne/parent/formateur/mentor> ; <papier/écran> ; cartes sur <appareil>
Sorties : <cours PDF, deck, interro blanche, options>
Coût : environ <N> minutes de travail et beaucoup de jetons (mesuré : un cours de 75 pages, 5 agents d'appoint, environ 1,4 million de jetons et 30 minutes)
À compléter : <champs>
Confidentialité : ces informations restent <sur cette machine | dans cette conversation et ses fichiers> ; les exports ne portent que le cours.
  (avec l'Atelier : le cadrage est gardé dans la base de votre Atelier (claude.ai) ; les besoins de
  lecture n'y sont pas écrits, seul le style l'est ; les exports ne portent que le cours.)
Je produis ce cours ? (oui / modifier ...)
```

## 5. Defaults when the user says "you decide"

These defaults never replace F4 and F5: the four styles are still shown, with the
recommended choice marked, and the user answers them.

Course PDF + deck + mock exam; user's language; "tu" for a minor, "vous" for an adult;
printed; cards on computer; the style `styles.py --recommend` proposes (`eco` when nothing points
elsewhere; `struggling-child` for a struggling child, `encre` for a black-and-white print); humour a little; 3 to 5 notions; no quote if
no inspiring person is named (a sure classic author may be used instead).
