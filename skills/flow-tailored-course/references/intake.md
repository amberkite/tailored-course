# Intake dialogue - six blocks, then a validated recap

Read at step 0. Nothing is produced before the user says yes to the recap.

## 1. Rules of the dialogue

- Ask in the user's language, detected from their first message: the French column below for a
  French speaker, the English column for an English speaker, a faithful translation for any other
  language. Never ask in English because these instructions are in English.
- **At most 4 questions per turn.** Each question offers options and marks a default.
  Use a structured question tool when the client has one; otherwise a numbered list the
  user can answer with "1b, 2a...".
- Skip a question the user already answered (a document dropped answers most of block B),
  except F4 and F5: they are always shown and answered, even when the brief already names a skin.
- "I don't know" or no answer becomes **"to complete"** in the recap. Never guess, never
  fill from stereotypes about an age or a job.
- Layout needs (dyslexia, attention) are asked as an **offer**, never as a diagnosis.
- Say once, at the start, that the learner's details stay on this machine and are never
  sent to an outside service.
- Suggested turn plan: turn 1 = block A; turn 2 = block B (plus the validation of the
  notion list and the prerequisites, B4 and B5, once steps 1 and 1b have found them); turn 3 = blocks C and D; turn 4 = block E;
  turn 5 = block F, F1 to F3; **turn 6 = F4 (the skin) and F5 (the layout), a turn of their own, never skipped,
  never folded into "you decide" without showing the options**; turn 7 = F6 (the outputs); turn 8 = recap.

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
| A1 | Who is using this skill? | Qui utilise ce cours ? | the learner; **a parent or tutor**; a trainer; a manager or mentor |
| A2 | How old is the learner? | Quel âge a l'apprenant ? | 8-11; **12-15**; 16-18; adult |
| A3 | First name or nickname to use in the course (optional)? | Un prénom ou un pseudonyme pour le cours (facultatif) ? | free text; **none** |
| A4 | Course language and form of address? | Langue du cours et adresse ? | French "tu"; French "vous"; English; default: **user's language, "tu" for a minor, "vous" for an adult** |

### B. What
| # | English | French | Options |
|---|---|---|---|
| B1 | Do you have a course document (course, syllabus, guide, regulation extract)? | Avez-vous un document de cours (cours, syllabus, référentiel, extrait de règlement) ? | **yes, here it is**; no, only the course name |
| B2 | If no document: country, school system and track, school year? (school) | Sans document : pays, système et filière, année ? (scolaire) | free text; "to complete" |
| B3 | If no document: framework, body, edition, certification targeted? (professional) | Sans document : référentiel, organisme, édition, certification visée ? (pro) | e.g. the CEFR B2 descriptors and the exam body; a first-aid certificate syllabus; the driving theory test; a cloud certification exam guide; a method's founding book |
| B4 | (after step 1) Here is the list of notions I found, with sources. Keep, remove, add? | Voici la liste des notions trouvée, avec ses sources. On garde, on retire, on ajoute ? | **keep as is**; edit |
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
| D4 | Would a particular layout help (larger text, more spacing, fewer items per page)? Only if you wish to say. | Une mise en page particulière aiderait-elle (texte plus grand, plus d'espace, moins d'éléments par page) ? Seulement si vous souhaitez le dire. | **standard**; larger and more spaced |

### E. Who the learner is
| # | English | French | Options |
|---|---|---|---|
| E1 | What does the learner love (hobbies, sports, games, animals, jobs, series)? | Qu'est-ce que l'apprenant aime (loisirs, sports, jeux, animaux, métiers, séries) ? | free text, ranked |
| E2 | What do they want to become or achieve (dream, personal or professional goal)? | Que veut-il devenir ou réussir (rêve, objectif personnel ou professionnel) ? | free text; "to complete" |
| E3 | Who inspires them (for a quote)? | Qui l'inspire (pour une citation) ? | free text; **nobody in particular** |
| E4 | Humour in the course? | De l'humour dans le cours ? | **yes, a little**; no |

### F. How
| # | English | French | Options |
|---|---|---|---|
| F1 | Alone or with a companion? | Seul ou accompagné ? | alone; **with a companion** |
| F2 | Printed or on screen? | Imprimé ou à l'écran ? | **printed**; screen; both |
| F3 | Which device for the cards? | Quel appareil pour les cartes ? | computer; Android; iPhone or iPad; paper (Leitner box); default **computer** |
| F4 | Which style (skin) for the course? (the four lines of `templates/<lang>.json`, key `skins`, each with its one-line description) | Quel habillage (skin) pour le cours ? | basic; clean; lisible; encre; **the skin of the recommended profile** marked as recommended (see below) |
| F5 | Layout: I suggest this profile, with one reason per setting; keep it, or change a setting? (labels in `templates/<lang>.json`, key `layout`) | Mise en page : je propose ce profil, avec une raison par réglage ; on le garde, ou on change un réglage ? | **the recommended profile**, `eco` when nothing points elsewhere (see below), then any of `support`, `size`, `density`, `writing` changed one by one |
| F6 | Which outputs? | Quelles sorties ? | **course PDF + Anki deck + mock exam (recommended minimum)**; plus NotebookLM sources; plus HTML practice; plus "Explore" simulations (notions whose parameters vary); plus video storyboards and slideshows |

**F4 and F5 are always asked**, in their own turn, even when the user said "you decide" for the
rest: the look and the page are what the learner holds in hand, and other agents tend to skip them.
Their exact wording, in English and in French, is in SKILL.md step 0. The renderers enforce it: a
source whose header has neither `skin:` nor `profile:` is refused (exit 2) unless `--defaults` is
given. Show F4 first: the four skins with their one-line description, the recommended one marked, and the
showcase `examples/layout/Skins_showcase.pdf` (the same two pages in each skin; on GitHub when the
folder is absent). Then F5.

**F4 and F5, the style and the layout (Goldilocks: a recommendation and a few steps, never a cockpit).** Compute the proposal
from the answers already given, with `scripts/layout.py`:
```bash
python3 "$SKILL_DIR/scripts/layout.py" --recommend "age=<A2>,struggling=<yes|no>,dyslexia=<yes|no>,reading=<paper|tablet>,bw=<yes|no>" --lang <fr|en>
```
`struggling=yes` when D4 asks for "larger and more spaced" or the user describes a reader in
difficulty; `dyslexia=yes` (dyslexia or low vision) only when the user says so, never inferred;
`reading` from F2 (screen: `tablet`); `bw` from F2 (printed on a monochrome laser); `review=yes` for a
quick revision of a course already followed. Leave out what is unknown: never guess. Show the profile (label `layout.profiles`), then each setting with its
value and its reason (`reasons`, one sentence each, sourced in `print.md` §0 and §3 to §5), and ask to keep or
change. The profiles: `eco` (the default since 0.10.0: basic, A4, 10.5 pt, full width, margins of 14 mm,
compact, normal zones; to spare paper, `print.md` §0), `struggling-child` (lisible, 14 pt, airy, large
zones), `pupil` (basic, 13 pt), `adult-paper` (encre, 12 pt, compact; basic for a struggling adult who
prints in colour), `adult-tablet` (clean, tablet page, 12 pt, small zones), `quick-review` (basic, 12 pt,
compact, small zones); without any particular need the proposal is `eco`. Never propose `eco`, or a
size under 12 pt, for a child or teenager who struggles, a dyslexic or low-vision reader, or with the
skin `lisible`: the readability rules are required there (`print.md` §0), and the renderers advise
against it, with a warning (`advice:`), but render it if the user keeps it. The profile's skin is the one marked as recommended in F4; the user's F4 answer wins
over the profile.
The choice becomes `profile: <name>` (and each setting changed: `skin:`, `support:`, `size:`,
`density:`, `writing:`) in the header of `course.md` and of the mock-exam sources, with `skin: <F4>`
always written (or the options
`--profile`, `--skin`, `--size`... at render time), and the `"skin"` key of `practice.json` and
`simulation.json`. For a long course, offer the layout explorer before printing (SKILL.md step 8). For a
long course printed for a confident adult who wants to keep 12 pt, offer `density: dense` (never for a
child, a struggling or a dyslexic reader; `print.md` §5); `eco` is shorter still.

Course size: deduced from C3 and the notion list (3 to 7 notions); ask only if unclear.

## 4. The recap (one page, then wait for "yes")

English template:
```
TAILORED COURSE - RECAP
For: <learner, age, language, address> - used by <user role>
Subject: <subject> - source: <document | official programme, URL, consulted on date>
Notions (in order): 1 ... 2 ... 3 ...
Prerequisites (tested first, catch-up page each): ... - source: <programme or framework section>
Goal and deadline: <goal> - <date or none> - <time per week>
Starting point: gaps <...> ; mastered <...> ; draft <yes/no>
Learner: interests <...> ; goal <...> ; inspiration <...> ; humour <yes/no>
Conditions: <alone/companion> ; <print/screen> ; cards on <device>
Style and layout: skin <basic/clean/lisible/encre> ; layout <profile, then the settings changed>
Outputs: <course PDF, deck, mock exam, options>
To complete: <fields>
Privacy: these details stay on this machine; exports carry the course only.
Shall I produce this course? (yes / change ...)
```

French template:
```
COURS SUR MESURE - RÉCAPITULATIF
Pour : <apprenant, âge, langue, adresse> - utilisé par <rôle>
Matière : <matière> - source : <document | programme officiel, URL, consulté le>
Notions (dans l'ordre) : 1 ... 2 ... 3 ...
Prérequis (testés d'abord, une page de rattrapage chacun) : ... - source : <section du programme ou du référentiel>
But et échéance : <but> - <date ou aucune> - <temps par semaine>
Point de départ : lacunes <...> ; acquis <...> ; brouillon <oui/non>
Apprenant : centres d'intérêt <...> ; objectif <...> ; inspiration <...> ; humour <oui/non>
Conditions : <seul/accompagné> ; <papier/écran> ; cartes sur <appareil>
Habillage / mise en page : habillage <basic/clean/lisible/encre> ; mise en page <profil, puis les réglages changés>
Sorties : <cours PDF, deck, interro blanche, options>
À compléter : <champs>
Confidentialité : ces informations restent sur cette machine ; les exports ne portent que le cours.
Je produis ce cours ? (oui / modifier ...)
```

## 5. Defaults when the user says "you decide"

These defaults never replace F4 and F5: the style and the layout are still shown, with the
recommended choice marked, and the user answers them.

Course PDF + deck + mock exam; user's language; "tu" for a minor, "vous" for an adult;
printed; cards on computer; the layout `layout.py --recommend` proposes (`eco` when nothing points
elsewhere; `struggling-child` for a struggling child, `encre` for a black-and-white print); humour a little; 3 to 5 notions; no quote if
no inspiring person is named (a sure classic author may be used instead).
