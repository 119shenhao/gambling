# New source read-only screening — 2026-12-02

Scope: public web-page reads only; no DEV/PROD writes or original post text copied into this report. Existing source registry and scheduled collector are unchanged. These are not GitHub Actions parser test results.

| Candidate | Observations | Activation status |
| --- | --- | --- |
| Forum Glücksspielsucht (DE) | SMF 2.1.6; recovery diary board and sample topic pages at offsets 0,15,30,45 readable; last displayed reply number #45. | Pending dedicated SMF parser, live runner and reuse permission. |
| Joueurs Info Service (FR) | Two sample threads display 6 and 2 replies respectively. | Hold: published site charter limits external reuse of user messages to attributed short quotations; no full-thread import absent suitable rights. |
| GAFA (JP) | Four story entries on index; two independent story pages readable. | Pending dedicated article parser, live runner and reuse permission. Small backlog. |
| Responsible Gambling Council (CA) | Success stories index readable, five story links. | Secondary candidate; individual pages, permissions and parser unverified. |
| Delaware Council (US) | Recovery stories landing page readable. | Secondary candidate; individual stories, permissions and parser unverified. |
| SOS Joueurs (FR) | Testimonials landing page readable. | Secondary candidate; individual stories, permissions and parser unverified. |
| Blessed Grace Social Services (SG) | Story page readable, includes video thumbnails. | Secondary candidate; standalone text availability, permissions and parser unverified. |

## Evidence URLs

- DE board: https://www.forum-gluecksspielsucht.de/forum/index.php/board,10.0.html
- DE topic: https://www.forum-gluecksspielsucht.de/forum/index.php?topic=6899.0
- DE pages: https://www.forum-gluecksspielsucht.de/forum/index.php/topic,6899.15.html ; https://www.forum-gluecksspielsucht.de/forum/index.php/topic,6899.30.html ; https://www.forum-gluecksspielsucht.de/forum/index.php/topic,6899.45.html
- DE terms: https://www.forum-gluecksspielsucht.de/forum/index.php?action=agreement
- FR samples: https://www.joueurs-info-service.fr/Forums/Forums-pour-les-joueurs/Addiction-Jeux-d-argent ; https://www.joueurs-info-service.fr/Forums/Forums-pour-les-joueurs/Addiction-au-jeux-en-ligne
- FR charter: https://www.joueurs-info-service.fr/Joueurs/Pages-satellites/Charte-du-site
- JP index: https://gafa-official.org/story/
- JP samples: https://gafa-official.org/story/story-5882/ ; https://gafa-official.org/story/story-5788/
- CA: https://responsiblegambling.org/for-the-public/problem-gambling-help/success-stories/
- US: https://www.deproblemgambling.org/Recovery/Stories
- SOS: https://www.sosjoueurs.org/temoignages
- SG: https://bgss.org.sg/stories

## Remaining gates

Existing collector requires approved, parser_verified, reuse_allowed, and nonempty permission_evidence. Existing parser dispatch does not support the new sources. Implement dedicated parsers only after checking permitted access; use a read-only live runner probe of at least two distinct topics/stories, verify source IDs and complete reply pagination (500 cap), verify privacy filtering, then enable DEV only when rights are established. Do not alter existing sources or production. No workflow dispatch was available in the current connector session.
