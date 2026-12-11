# Topic taxonomy - canonical vocabulary

Vocabulary of the `Topic::<theme>` tags proposed by the skill, organised by broad domain of knowledge. Goal: avoid anarchic proliferation (`Topic::Verb` / `Topic::Verbs` / `Topic::verbs`) by offering a stable vocabulary. The list is a **starting point**, not an exhaustive catalogue.

## Index by domain

Foreign languages, Mathematics, Sciences (Physics, Chemistry, Biology), History / Geography / Humanities, Economics / Finance / Accounting, Management / Leadership / Soft skills, Computing / Programming, Medicine / Health, Law, Arts / Literature / Culture.

## Before creating a new Topic::

When the skill wants to tag a card with a topic, it follows this procedure:

1. **Search the vocabulary first** (`grep`, or by keywords of the concept).
2. **Topic exists? Reuse it as is.** No spelling variants (`Topic::Reciprocity` yes; not `Topic::Reciprocite`).
3. **Topic absent but close to an existing one?** Prefer the existing one over a near-duplicate. E.g. if `Topic::Vocab-Character` exists and a card is about personality traits, reuse it rather than invent `Topic::Personality`.
4. **Really new?** The skill flags it in Phase 2: "New topic `Topic::X` not in the vocabulary. OK to add it?". If the user agrees, add it to the right section of this file.

## Naming rules

1. Mandatory `Topic::` prefix (to tell it from other tag types: `Type::`, `Bloom::`, `Page::`).
2. **Hyphens between words, initial capital**: `Topic::Conjugation-Present`.
3. **Singular preferred**: `Topic::Irregular-Verb` rather than `Topic::Irregular-Verbs`.
4. **No accents** (Anki and filter compatibility): `Topic::Personal-Data`.
5. **Sub-topics with `-`**: `Topic::Vocab-Character` (sub-theme of `Topic::Vocab`).
6. **1-4 `Topic::` tags per card** at most (beyond that it is noise).

---

## Domain: Foreign languages

### Cross-language topics (all languages)

```
Topic::Conjugation
Topic::Conjugation-Present
Topic::Conjugation-Past
Topic::Conjugation-Future
Topic::Conjugation-Conditional
Topic::Conjugation-Imperative
Topic::Conjugation-Subjunctive
Topic::Conjugation-Infinitive
Topic::Conjugation-Participle
Topic::Regular-Verb
Topic::Irregular-Verb
Topic::Separable-Verb
Topic::Reflexive-Verb
Topic::Auxiliary
Topic::Modality
Topic::Passive-Voice

Topic::Article-Definite
Topic::Article-Indefinite
Topic::Article-Partitive
Topic::Grammatical-Gender
Topic::Plural
Topic::Irregular-Plural
Topic::Declension

Topic::Pronoun-Personal
Topic::Pronoun-Possessive
Topic::Pronoun-Demonstrative
Topic::Pronoun-Relative
Topic::Pronoun-Interrogative

Topic::Adjective
Topic::Adjective-Agreement
Topic::Adjective-Comparative
Topic::Adjective-Superlative
Topic::Adverb

Topic::Preposition
Topic::Fixed-Preposition
Topic::Conjunction
Topic::Subordinate-Clause
Topic::Conditional-Clause
Topic::Temporal-Clause
Topic::Causal-Clause
Topic::Reported-Speech
Topic::Negation
Topic::Question
Topic::Word-Order
Topic::False-Friends
Topic::Idiom
```

### Language-specific topics (examples; add the same way for any language)

```
Topic::Ser-Estar                (Spanish)
Topic::Por-Para                 (Spanish)
Topic::Preterite-Imperfect      (Spanish)
Topic::Subjunctive-Trigger      (Spanish)

Topic::Case-Nominative          (German)
Topic::Case-Accusative
Topic::Case-Dative
Topic::Case-Genitive
Topic::Strong-Declension
Topic::Weak-Declension
Topic::Modal-Verb
Topic::Perfect-Tense
Topic::Konjunktiv-II

Topic::Present-Simple           (English)
Topic::Present-Perfect
Topic::Past-Simple
Topic::Phrasal-Verb
Topic::Gerund-Infinitive
Topic::Conditional-Type-0-1-2-3
```

### Vocabulary by semantic field (cross-language)

```
Topic::Vocab-Character
Topic::Vocab-Emotion
Topic::Vocab-Family
Topic::Vocab-Relationships
Topic::Vocab-Body
Topic::Vocab-Health
Topic::Vocab-Illness
Topic::Vocab-Nature
Topic::Vocab-Animals
Topic::Vocab-Weather
Topic::Vocab-Travel
Topic::Vocab-Home
Topic::Vocab-Cooking
Topic::Vocab-Food
Topic::Vocab-Clothing
Topic::Vocab-Sport
Topic::Vocab-Leisure
Topic::Vocab-Work
Topic::Vocab-School
Topic::Vocab-Economy
Topic::Vocab-Politics
Topic::Vocab-Technology
Topic::Vocab-Communication
```

---

## Domain: Mathematics

```
Topic::Algebra
Topic::Equation
Topic::Quadratic-Equation
Topic::Equation-System
Topic::Inequality
Topic::Function
Topic::Linear-Function
Topic::Quadratic-Function
Topic::Derivative
Topic::Integral
Topic::Limit
Topic::Sequence
Topic::Logarithm
Topic::Exponential
Topic::Trigonometry

Topic::Geometry
Topic::Pythagorean-Theorem
Topic::Thales-Theorem
Topic::Vector
Topic::Coordinate-System
Topic::Area-Volume
Topic::Transformations

Topic::Probability
Topic::Statistics
Topic::Mean-Median-Mode
Topic::Variance-Standard-Deviation
Topic::Probability-Distribution
Topic::Combinatorics
```

---

## Domain: Sciences (Physics, Chemistry, Biology)

### Physics

```
Topic::Mechanics
Topic::Newton-Laws
Topic::Energy
Topic::Kinematics
Topic::Electricity
Topic::Ohm-Law
Topic::Electric-Circuit
Topic::Magnetism
Topic::Optics
Topic::Waves
Topic::Thermodynamics
Topic::Atomic-Physics
Topic::Relativity
```

### Chemistry

```
Topic::Atomic-Structure
Topic::Periodic-Table
Topic::Chemical-Bond
Topic::Covalent-Bond
Topic::Ionic-Bond
Topic::Chemical-Reaction
Topic::Equation-Balancing
Topic::Acid-Base
Topic::Redox
Topic::Chemical-Kinetics
Topic::Stoichiometry
Topic::Organic-Chemistry
```

### Biology

```
Topic::Cell
Topic::Mitosis-Meiosis
Topic::DNA-RNA
Topic::Genetics
Topic::Heredity
Topic::Evolution
Topic::Species-Classification
Topic::Human-Anatomy
Topic::Nervous-System
Topic::Cardiovascular-System
Topic::Digestive-System
Topic::Respiratory-System
Topic::Reproductive-System
Topic::Photosynthesis
Topic::Cellular-Respiration
Topic::Ecosystem
Topic::Microbiology
Topic::Immunology
```

---

## Domain: History / Geography / Humanities

### History

```
Topic::Antiquity
Topic::Middle-Ages
Topic::Renaissance
Topic::French-Revolution
Topic::Industrial-Revolution
Topic::WWI
Topic::WWII
Topic::Cold-War
Topic::Decolonisation
Topic::History-Europe
Topic::History-Americas
Topic::Historical-Figure
Topic::Treaty
Topic::Political-Movement
Topic::Religious-Movement
Topic::Artistic-Movement
```

### Geography

```
Topic::Political-Geography
Topic::Physical-Geography
Topic::Climate
Topic::Demography
Topic::Urbanisation
Topic::Globalisation
Topic::Natural-Resources
Topic::World-Energy
Topic::Capital-Country
Topic::River-Mountain
Topic::Region-Europe
Topic::Region-World
```

### Philosophy / Ethics / Religion

```
Topic::Thinker
Topic::Ancient-Philosophy
Topic::Modern-Philosophy
Topic::Contemporary-Philosophy
Topic::Ethics
Topic::Logic
Topic::Metaphysics
Topic::Epistemology
Topic::Religion-Christianity
Topic::Religion-Islam
Topic::Religion-Judaism
Topic::Religion-Hinduism
Topic::Religion-Buddhism
```

---

## Domain: Economics / Finance / Accounting

```
Topic::Microeconomics
Topic::Macroeconomics
Topic::Supply-Demand
Topic::Market
Topic::Inflation
Topic::Unemployment
Topic::GDP
Topic::Monetary-Policy
Topic::Fiscal-Policy
Topic::International-Trade
Topic::Money

Topic::Financial-Markets
Topic::Equity
Topic::Fixed-Income
Topic::Derivative
Topic::Yield-Curve
Topic::Time-Value-Money
Topic::DCF
Topic::CAPM
Topic::Risk-Return
Topic::Portfolio-Management
Topic::Valuation

Topic::Accounting
Topic::Balance-Sheet
Topic::Income-Statement
Topic::Cash-Flow
Topic::IFRS
Topic::Accounting-Standard
Topic::Audit
Topic::Taxation
```

---

## Domain: Management / Leadership / Soft skills

```
Topic::Self-Awareness
Topic::Self-Regulation
Topic::Motivation
Topic::Empathy
Topic::Emotional-Intelligence
Topic::Communication
Topic::Nonviolent-Communication
Topic::Feedback
Topic::Coaching
Topic::Mentoring
Topic::Negotiation
Topic::Conflict-Resolution
Topic::Influence
Topic::Persuasion

Topic::Time-Management
Topic::Prioritisation
Topic::Delegation
Topic::Decision-Making
Topic::Problem-Solving
Topic::Critical-Thinking
Topic::Systems-Thinking
Topic::Strategy

Topic::Leadership-Style
Topic::Servant-Leadership
Topic::Transformational-Leadership
Topic::Reciprocity
Topic::Team-Management
Topic::Recruitment
Topic::Performance-Management
Topic::Diversity-Inclusion
Topic::Company-Culture
Topic::Change-Management
Topic::Innovation
```

---

## Domain: Computing / Programming

```
Topic::Algorithm
Topic::Data-Structure
Topic::Complexity
Topic::Object-Oriented
Topic::Functional-Programming
Topic::Recursion
Topic::Design-Pattern
Topic::Concurrency
Topic::Async

Topic::Python
Topic::JavaScript
Topic::Java
Topic::Go
Topic::Rust
Topic::SQL
Topic::HTML-CSS

Topic::Web-Backend
Topic::Web-Frontend
Topic::API-REST
Topic::API-GraphQL
Topic::Microservices
Topic::Docker
Topic::Kubernetes
Topic::Cloud

Topic::Database
Topic::Relational-SQL
Topic::NoSQL
Topic::Cache
Topic::Message-Queue

Topic::Security
Topic::Cryptography
Topic::Authentication
Topic::OWASP

Topic::Machine-Learning
Topic::Deep-Learning
Topic::Neural-Network
Topic::LLM
Topic::Computer-Vision
Topic::NLP
```

---

## Domain: Medicine / Health

```
Topic::Anatomy
Topic::Physiology
Topic::Pharmacology
Topic::Pathology
Topic::Symptom
Topic::Diagnosis
Topic::Treatment
Topic::Cardiology
Topic::Neurology
Topic::Pulmonology
Topic::Gastroenterology
Topic::Endocrinology
Topic::Oncology
Topic::Paediatrics
Topic::Geriatrics
Topic::Psychiatry
Topic::First-Aid
Topic::Medical-Imaging
```

---

## Domain: Law

```
Topic::Civil-Law
Topic::Criminal-Law
Topic::Commercial-Law
Topic::Labour-Law
Topic::Family-Law
Topic::Constitutional-Law
Topic::Administrative-Law
Topic::International-Law
Topic::European-Law
Topic::Procedure
Topic::Contract
Topic::Liability
Topic::Intellectual-Property
```

---

## Domain: Arts / Literature / Culture

```
Topic::Literary-Author
Topic::Literary-Movement
Topic::Literary-Genre
Topic::Figure-Of-Speech
Topic::Versification
Topic::Novel
Topic::Poetry
Topic::Theatre

Topic::Art-History
Topic::Painting
Topic::Sculpture
Topic::Architecture
Topic::Artistic-Movement

Topic::Music-Theory
Topic::Music-History
Topic::Cinema
```

---

## Usage notes

- This vocabulary is **living**: the skill may propose adding a missing topic in Phase 2.
- Topics are **complementary** to the `Type::` tag (card format: Basic / Cloze / VocabL2 / ...) and to the `Bloom::` tag (cognitive level).
- A typical card has: 1 deck (hierarchical path) + 1 `Type::` + 1 `Bloom::` + 1-4 `Topic::` + 0-1 `Page::`.
