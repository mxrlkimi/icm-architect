# {NN}_check - test the result before it leaves

One job: say whether `{last work stage}`'s result meets the rules it was made under. This stage did not write the result, and it does not fix it.

## Inputs
- Working (this run): `../{last-work-stage}/output/{file}`
- Working (this run): `../01_{first-stage}/output/` or the run's input folder (to confirm nothing was dropped)
- Reference (every run): `../../_shared/{rules-file}.md` (each rule the result must meet, and what "done" holds)

Do NOT load: the work stages' contracts, their `references/` or `examples/`, earlier runs. If the check needs a fact from them, that fact belongs in `_shared/`.

## Process
1. Treat each rule in the reference files as one test.
2. Run every test on every item, if the result is a batch. For each failure, write the item and quote the part that fails.
3. Write one line: how many tests passed and how many failed.

## Outputs
- `check.md` -> `output/`. First line `pass`, or `fail: <stage to run again>`. The failures follow.

## Check
A person reads the result and `check.md` together, then ships the result or sends it back to the named stage.
