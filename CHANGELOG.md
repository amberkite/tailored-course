# Changelog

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
