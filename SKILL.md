---
name: icm-architect
description: Design work into an ICM (Interpretable Context Methodology) workspace, where folder structure is the agent architecture. Use to build one from a process, an idea or this session; to restructure or audit an existing folder, repo or vault; for a second brain or a map of an organization or codebase; or to turn transcripts and research into material for lectures, scripts or docs.
license: MIT
---

# ICM Architect

Build workspaces where the folder structure does the orchestration. One agent, reading the right files at the right moment, replaces a multi-agent framework: numbered folders carry sequencing, hierarchy carries context scoping, plain markdown files carry state. A person can open any folder and see what state the system is in, because state is just files. The routing files are the catalog: small and stable, they point at the shelves where the content lives.

Method: Interpretable Context Methodology (Van Clief & McDermott, arXiv:2603.16021, MIT-licensed). It runs in any agent or model that can read files: nothing in a workspace depends on one vendor's tools.

## The invariants

Every ICM starts from these ten. They are defaults: when you know what works and need a nuanced change, break one on purpose and write why in the nearest `CONTEXT.md` or `AGENTS.md`.

1. **One folder, one job** (Unix, Parnas). Each folder does a single step or holds a single kind of thing, and states its own purpose in a file inside itself. The structure is the documentation.
2. **A small, stable entry file.** `AGENTS.md` at the root answers "where am I, where does everything live, where do I go for task X" and nothing else. Under ~60 lines; it routes and never holds content. A tool that looks for another file name gets a one-line pointer to it, never a second copy (see [references/core.md](references/core.md), Naming).
3. **Numbering encodes order.** `01_`, `02_`, ... where sequence matters.
4. **Every working folder has a contract.** A `CONTEXT.md`: what it reads (inputs), what it does (process), what it writes (outputs), how it is checked. See [assets/templates/stage-CONTEXT.md](assets/templates/stage-CONTEXT.md).
5. **Factory vs. product** (continuous delivery). Reference material (rules, voice, schemas, templates: stable across runs) lives apart from working artifacts (outputs, drafts: new every run), because they ask different things of the model: references constrain, inputs are worked on. Configure the factory once; the product is what each run emits.
6. **Every step ends at a check** (Horvitz, Shneiderman). Each output is a plain file a person can open, edit and save. Nothing moves on until it passes the check its stage names under `## Check`: a person, a script, or a small model. A check that isn't a person writes `check.md` beside the output, first line `pass` or `fail: <why>`; a fail stops the run there. The stop is the point: a wrong turn caught here is not amplified downstream.
7. **Load only what the step needs.** A step reads its contract, its references and its inputs, never the whole workspace: under about 8,000 tokens (the step budget; [references/core.md](references/core.md), Keeping steps small). Prevent, don't compress.
8. **Plain text, linkable, queryable** (Kernighan, Pike). Markdown + YAML frontmatter. Links make it a graph; frontmatter labels make it queryable. One home per fact; a link beats a copy. Links and input paths are relative and must resolve; wikilinks only in a declared Obsidian vault. The first heading names the file and its job, so `grep -rm1 '^# ' .` lists any tree.
9. **Status lives on disk:** what exists, or one status line in the file it describes. Generated indexes (`_index.md`, file maps, `_search.db`) are rebuilt by script, never hand-edited.
10. **Instantiate by copying.** A new unit of work is a copy of a template, not a blank page. Templates live in `_templates/`, scripts in `_tools/`.

## Choose a mode

- **Build**: from a described process, idea, or problem.
- **Session**: from the work done in this conversation ("make this session a workspace").
- **Restructure**: an existing folder, repo, or vault that needs ICM structure.
- **Audit**: report how an existing folder meets the invariants, and change nothing.

Some forms bring their own pipeline (System map; Knowledge bundle from sources). Their reference says which steps it replaces.

## Three primitives

Every ICM is built from three things:

- **Sequence**: numbered folders; each step's `output/` is the next step's input.
- **Shelf**: a folder of same-shaped files, each copied from one template.
- **Catalog**: a small file that points down and stores no content: `AGENTS.md`, a `CONTEXT.md`, a generated index or graph.

The forms below are recipes over these. Nest them freely; each level keeps its own small catalog that links down and stops. An Umbrella is one catalog over several pipelines, with their shared shelf at the root. When no form fits, build from the three and name the recipe in the entry file.

## Build mode

**1. Extract the structure from dialogue.** The structure is already in how the person describes the work: surface theirs, don't impose one. Restate the job in one line, and note what their words already settle. Then ask one batch of two to four questions about what is still open:

| Ask | The answer becomes |
|---|---|
| What is the repeating unit of work? (an episode, a client, a report, a person) | the form (step 2), and the stage or record name |
| Walk me through one run. Where do you stop and check before going on? | each stop they name ends a stage; what they check becomes its `## Check` |
| What stays the same every run (voice, rules, schema), and what is new? | stable: `_shared/` (factory); new: `output/` or a record (product) |
| What leaves the workspace, and how do you know it is good? | the last stage's output, and the rules its check tests |
| Who else touches this, and what must they find without asking? | rows in the `AGENTS.md` routing table |

Ask a second batch only if an answer changes the form or the stage list. The step is done when you can name the unit, each stage or shelf, and each check. "You decide" is a fine answer: pick a sane default, write it where it belongs, and start that line with `(assumed)`. Remove the mark when the person confirms the default.

**2. Pick the form.** Read [references/forms.md](references/forms.md) and choose:

| Form | Built from | Reach for it when |
|---|---|---|
| **Pipeline** | a sequence | the same steps run again, a deliverable each run |
| **Record library** | a shelf of records with a status line each | the unit is a record that accumulates (person, client, session) |
| **Knowledge bundle** | shelves of linked notes, often filled by a sequence from sources | the product is the knowledge: how someone thinks, or the ideas an artifact will be built from |
| **Context map** | shelves of teams, processes and data, linked by `consumes:` / `produces:` | the subject is an organization |
| **System map** | shelves of nouns and verbs plus an impact index, filled by a gated sequence | a tree later agents will edit |

If the whole job fits in one saved prompt, say so, offer the prompt, and stop here.

**3. Scaffold only what runs today.** Copy starters from [assets/templates/](assets/templates/) and the scripts you need from [scripts/](scripts/) into `_tools/`. Make a folder for each stage the person walked you through, and for nothing else: three real stages beat seven imagined ones. If a script or a model checks the final result, end the sequence with a check stage copied from [assets/templates/check-CONTEXT.md](assets/templates/check-CONTEXT.md).

**4. Write the contracts.** Root `AGENTS.md` (identity + routing table, from `assets/templates/entry.md`), plus the one-line pointer for each agent the owner uses that reads another name, always including the one you are running in ([references/core.md](references/core.md), Naming); root `CONTEXT.md` (the pipeline or schema), one `CONTEXT.md` per working folder, `setup/questionnaire.md` if the factory needs configuring per user. Inputs are exact backticked paths, split into working (this run) and reference (every run). If a fact can go stale (a price, a law, a platform rule), look it up before you write it, and write the source and date beside it.

**5. Validate with the walk test** (below).

**6. Hand it over.** Show the tree and the file count. Say how to start a run: open the folder in any agent, put this run's material where the first contract reads it, and say "new run". List every `(assumed)` line for the person to confirm. Offer to do the first run now.

## Session mode

1. Read this conversation. In chat, write a short report: the job, the steps in order, where the person stopped to check or correct, what they corrected, and which outputs were good.
2. Ask the person to correct the report and to name the target folder.
3. Build from the report, starting at Build step 2. Steps become stages. Each correction becomes a rule in `_shared/`. A good output goes in the `examples/` of the stage that made it.
4. Keep secrets, private paths, personal data and the raw transcript out of the workspace.

## Restructure mode

**1. Inventory before touching.** List the tree. For each area note what it is, when it was last touched, and what refers to it. Never delete or move in this pass.

**2. Find the hidden form.** Ask the owner (or infer and confirm): what is the repeating unit here? Where does work enter and leave? The mess usually contains a real pipeline, library, or map that grew without a skeleton: extract it, don't replace it.

**3. Classify every file** into one of five roles:
- **Catalog**: identity and routing (becomes or feeds `AGENTS.md` and index files; an existing `CLAUDE.md`, `GEMINI.md` or similar becomes a one-line pointer once its content has a home in `AGENTS.md` or a shelf, at step 6)
- **Contract**: how a step works (becomes a `CONTEXT.md`)
- **Factory**: stable reference (goes to `_shared/`)
- **Product**: run-specific artifacts (goes to a stage's `output/` or a record folder)
- **Dead**: stale, duplicated, or superseded (propose `_archive/`, never delete), and only once step 4 finds nothing that depends on it

**4. Find what points at each file before proposing a move.** Apparent disuse is not proof. Check links inside the workspace, sibling `../` paths, symlinks, and consumers outside it: other repos, configs, scheduled jobs, agent configs that hardcode a path. Nothing in the tree names the outside consumers, so ask the owner. A file with a live referrer is held, or moved only if every referrer is updated in the same change.

**5. Propose before moving.** Present the target tree and a migration map (old path, new path, role, referrers found). Get approval against step 4's findings. This is a check in a method built on checks: honor it.

**6. Migrate: copy, verify, then remove.** Confirm the workspace is tracked or backed up first. Before any copy or rename, check whether the destination already exists case-folded: on Windows and macOS, renaming a file to `CONTEXT.md` silently overwrites an existing `context.md`, and a file inventory will not show the collision; surface every hit at the approval gate. Copy to the new home, verify parity (file count and content hash; for zipped office formats, compare the unzipped content), then remove the original, leaving a link where anything referred to it. Write the entry file and contracts, and dedupe toward one home per fact. If the structure will be reused, keep the blank template apart from this filled-in deployment.

**7. Validate with the walk test.** Then hand it over as in Build step 6.

## Audit mode

Read-only: the audit writes nothing into the folder.

1. **Inventory.** List the tree two levels deep, with file counts and last-modified dates.
2. **Test each invariant.** It passes, or it is a finding: the invariant, the exact path, what it costs in practice, and the smallest fix. Look first for content in a routing file (2), a stage with no check (6), the same fact in two hand-edited files (8: diff them and show the drift), a hand-made index that is stale (9: name the missing entries), and records that drifted from their template (10).
3. **Run the link check** from the skill, pointed at the folder: `python -I <this skill>/scripts/links.py <folder>`.
4. **Report.** Order the findings by cost. Say how much of the shape is already there, the three fixes to do first, and what you would leave as it is. If the owner wants the fixes, continue with Restructure mode at step 2, reusing this inventory.

## The walk test

Give the workspace to a subagent that has not seen this conversation. If you cannot, walk it yourself as an agent with no memory, and open only the paths the files name:

- Open the root. Can you answer *where am I* and *where do I go for the current task* within the entry file plus at most two more reads?
- Pick any working folder. Does its contract name exact input paths, the job, the output, and the check?
- Can you state status purely from what exists on disk, including any `check.md` verdicts?
- Is any routing file carrying content? Move it to a shelf; leave a pointer.
- Is any fact stored in two places? Pick one home; link from the other.
- Does `python -I _tools/links.py` pass (or, with no Python, does every link you follow resolve)? After a restructure, it shows every link and contract input inside the tree still resolves; consumers outside it are the owner's list from step 4.
- Does one contract plus its inputs stay inside the step budget (invariant 7)?
- Is every broken invariant explained where it breaks?

Then run the form's own checks, in its reference. If a step fails, fix the structure, not by explaining more but by moving or splitting files until the walk works.

## Guardrails

- **Match the structure to the repetition.** The ladder runs: chat, then a saved prompt or skill, then folders and one agent. Climb a rung only when the rung below is automated and repeating. A workspace for a thing done twice is scaffolding, not architecture.
- **Let it harden.** A step that is code names its command, run from the workspace root, e.g. `` 3. Run `python _tools/count_rows.py stages/03_tally/output/rows.csv` ``: the command is the step. A stage may keep `examples/`, one real input and one good output from a run you liked, listed under Inputs. In a working ICM, fold a stage nobody edits, script a check that never fails, and split a contract that keeps growing. If a rule is skipped again and again, see [references/enforcement.md](references/enforcement.md).
- **Know where ICM loses.** Real-time multi-agent collaboration, high-concurrency multi-user serving, and automated mid-pipeline branching genuinely need framework code. ICM is for sequential, checked, repeatable work: most knowledge work, but not all of it.

## References

- [references/core.md](references/core.md): the five-layer context hierarchy, the contract format, naming, library rules. Read when writing contracts or when a structural call is contested.
- [references/forms.md](references/forms.md): the five forms in depth: skeletons, moves, failure modes, and search for large shelves. Read at step 2 of Build or Restructure.
- [references/system-map.md](references/system-map.md): the audit pipeline for a System map. Read when that form is chosen.
- [references/bundle-from-sources.md](references/bundle-from-sources.md): building a Knowledge bundle from transcripts, interviews or research, with every quote checked. Read when that variant is chosen.
- [references/enforcement.md](references/enforcement.md): hooks and gates for a rule that agents skip. Read only after a workspace has run for some weeks.
- [assets/templates/](assets/templates/): copyable starters. Any form: `entry.md` (copied to the root as `AGENTS.md`), `CONTEXT.md`, `stage-CONTEXT.md`, `check-CONTEXT.md`, `questionnaire.md`. Context map: `context-map-node.md`, `context-map-schema.md`. System map: `object.md`, `process.md`. Bundle from sources: `concept.md`, `source.md`, `plan.md`, `claim.md`, `bundle-schema.md`, `keep-out.txt`.
- [scripts/](scripts/): optional standard-library Python, copied into a workspace's `_tools/`. `links.py` checks that links and input paths resolve (`--graph` also writes the graph); `viz.py` draws one or more graphs as `viz.html`; `index.py` writes `_index.md` from the notes; `search.py` ranks the notes for some words (large shelves only); `quotes.py` checks quotes against their sources and keeps keep-out phrases out.
