# Changelog

## [0.6.0](https://github.com/amberkite/tailored-course/compare/v0.5.0...v0.6.0) (2026-12-17)


### ⚠ BREAKING CHANGES

* **flow-tailored-course:** Typst is the only PDF engine; form fields in the shared brick (0.16.0) ([#25](https://github.com/amberkite/tailored-course/issues/25))

### Features

* **atelier:** comments of 16/12, lots 1 to 4 (0.21.0) ([a841703](https://github.com/amberkite/tailored-course/commit/a841703e0a576666c2a7317dbc804d825a93b4f9))
* fixes from the second real test (flow-tailored-course 0.15.0) ([#23](https://github.com/amberkite/tailored-course/issues/23)) ([652f4a3](https://github.com/amberkite/tailored-course/commit/652f4a3a68d48e2c82529aaa7967fa2bff297714))
* **flow-tailored-course:** drop the course document in the Atelier (0.17.0) ([#27](https://github.com/amberkite/tailored-course/issues/27)) ([7fb7e95](https://github.com/amberkite/tailored-course/commit/7fb7e95c01bbd331188165212059fcc227bbc858))
* **flow-tailored-course:** quiz leak check, current-level question, cost in the recap ([#19](https://github.com/amberkite/tailored-course/issues/19)) ([f154a67](https://github.com/amberkite/tailored-course/commit/f154a67b9ca0ca7d40a81803e52b26df31e11414))
* **flow-tailored-course:** the page colour of a skin shows on the screen and never prints (0.19.0) ([#32](https://github.com/amberkite/tailored-course/issues/32)) ([38ef1ac](https://github.com/amberkite/tailored-course/commit/38ef1ac5a15c33a0d0f7cbba04a9d5b627e91693))
* **flow-tailored-course:** the style is chosen once the content exists (0.18.0) ([#30](https://github.com/amberkite/tailored-course/issues/30)) ([f4b65e7](https://github.com/amberkite/tailored-course/commit/f4b65e776d5a903be64e197159bde90d424b7f47))
* **flow-tailored-course:** Typst is the only PDF engine; form fields in the shared brick (0.16.0) ([#25](https://github.com/amberkite/tailored-course/issues/25)) ([a5f3495](https://github.com/amberkite/tailored-course/commit/a5f34951e46b79995a7ac4ae84e96ccf18c8b143))
* formula PDFs, scope rules, Typst fixes, one Anki package core (flow-tailored-course 0.13.0, build-anki-deck 1.5.0) ([#21](https://github.com/amberkite/tailored-course/issues/21)) ([aaadfcc](https://github.com/amberkite/tailored-course/commit/aaadfcc4a90d3f14b6d8d235ad75e8c932dd0ce2))
* sign-chart simulation and roadmap follow-ups (flow-tailored-course 0.14.0) ([#22](https://github.com/amberkite/tailored-course/issues/22)) ([f2221a6](https://github.com/amberkite/tailored-course/commit/f2221a66e0b4d65c63d1cd90090771eb22b5935b))
* **training:** the Training page follows the dark mode in both designs; a browser test (Safari-ready, run in Chromium) ([#28](https://github.com/amberkite/tailored-course/issues/28)) ([591e836](https://github.com/amberkite/tailored-course/commit/591e8360bbd50f5ed0c1f7586da83ffd1e0dd517))


### Bug Fixes

* **flow-tailored-course:** a way back from every catch-up page (0.16.1) ([#24](https://github.com/amberkite/tailored-course/issues/24)) ([5589226](https://github.com/amberkite/tailored-course/commit/558922661b10daba8053433165169875d940d0f1))
* **taste:** every text of a dealt palette reads (4.5:1), in light mode too ([#35](https://github.com/amberkite/tailored-course/issues/35)) ([69ed74a](https://github.com/amberkite/tailored-course/commit/69ed74a068c8e2ea62ca13d6c0b4db07c4d6235b))

## [0.5.0](https://github.com/amberkite/tailored-course/compare/v0.4.1...v0.5.0) (2026-12-14)


### Features

* **flow-tailored-course:** wire the optional Atelier page to the skill ([#17](https://github.com/amberkite/tailored-course/issues/17)) ([65385ae](https://github.com/amberkite/tailored-course/commit/65385aebf2a454c639cac04172200e26d16329e9))

## [0.4.1](https://github.com/amberkite/tailored-course/compare/v0.4.0...v0.4.1) (2026-12-13)


### Bug Fixes

* **flow-tailored-course:** name GitHub for the DDD example in print.md, and check the release zips in CI ([#15](https://github.com/amberkite/tailored-course/issues/15)) ([68a04c6](https://github.com/amberkite/tailored-course/commit/68a04c6ad5b8ea97b9a19a455c328d75b3e46434))

## [0.4.0](https://github.com/amberkite/tailored-course/compare/v0.3.0...v0.4.0) (2026-12-13)


### ⚠ BREAKING CHANGES

* **flow-tailored-course:** render_pdf.py and render_typst.py refuse (exit 2) a source whose header has neither skin: nor profile: when no --skin or --profile is given; --defaults renders it with eco and says so. SKILL.md step 0 holds the intake questions F4 and F5 word for word in English and French.

### Features

* **flow-tailored-course:** automatic links between statement, answer, mentions and key terms ([#9](https://github.com/amberkite/tailored-course/issues/9)) ([3307584](https://github.com/amberkite/tailored-course/commit/330758492c5c7993045beda851514f2bb202c0d6))
* **flow-tailored-course:** eco default layout, and the style and layout are always asked ([#12](https://github.com/amberkite/tailored-course/issues/12)) ([8bd4f67](https://github.com/amberkite/tailored-course/commit/8bd4f6777ea116cf12682005fe8a36bf4d667575))
* **flow-tailored-course:** print options for long courses (dense density, footer on every page, wide figure) ([#11](https://github.com/amberkite/tailored-course/issues/11)) ([d31455f](https://github.com/amberkite/tailored-course/commit/d31455f5d245f1567ee0fe552bb91bc704cc918d))


### Bug Fixes

* **flow-tailored-course:** advise, never refuse, a size under 12 pt (0.10.1) ([#13](https://github.com/amberkite/tailored-course/issues/13)) ([1a592ac](https://github.com/amberkite/tailored-course/commit/1a592ac70085e9661131b505ee6d0374a309eaaf))

## [0.3.0](https://github.com/amberkite/tailored-course/compare/v0.2.0...v0.3.0) (2026-12-12)


### Features

* **flow-tailored-course:** the colours of a skin live in one W3C design tokens file ([#8](https://github.com/amberkite/tailored-course/issues/8)) ([8d3f95a](https://github.com/amberkite/tailored-course/commit/8d3f95ac4a1a8cfe1376b6c00286e4d283b59894))
* **flow-tailored-course:** Typst PDF engine, PDF/UA-1, four skins ([#5](https://github.com/amberkite/tailored-course/issues/5)) ([c666609](https://github.com/amberkite/tailored-course/commit/c666609a52f0c078733d04e4daef3ceeeef595a7))


### Bug Fixes

* **flow-tailored-course:** always ask the style and the layout in the intake ([#7](https://github.com/amberkite/tailored-course/issues/7)) ([138c41a](https://github.com/amberkite/tailored-course/commit/138c41a4e1d4089d138a8be00230810acabf44c3))

## [0.2.0](https://github.com/amberkite/tailored-course/compare/v0.1.0...v0.2.0) (2026-12-12)


### Features

* **release:** self-contained skill zips and a single install guide ([#3](https://github.com/amberkite/tailored-course/issues/3)) ([36a7681](https://github.com/amberkite/tailored-course/commit/36a7681baaa2ff33c2aa35e21624f49d01f8f44a))
* use the skills from any agent (OpenCode, Codex, Gemini CLI, Cursor, Copilot, claude.ai) on macOS, Windows and Linux ([#2](https://github.com/amberkite/tailored-course/issues/2)) ([1cd3304](https://github.com/amberkite/tailored-course/commit/1cd330435a341e0cf6192f95089b6ca323c93ab2))
