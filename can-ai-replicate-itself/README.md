# Can AI replicate itself? I tried to build a second me

Measurements behind the post [Can AI replicate itself? I tried to build a second me](https://interlusion.dev/en/blog/can-ai-replicate-itself/) ([German](https://interlusion.dev/blog/kann-ki-sich-selbst-kopieren/)), online from 29 January 2027.

Christopher Langton's self-reproducing loop from 1984, taken apart, and a Python program that prints itself.

| Script | What it does |
| --- | --- |
| `loop.py` | The loop and its rules. Prints it at several steps. |
| `table_check.py` | Compares the rule table with Table I of Langton's paper. |
| `mutations.py` | Changes every cell to every other state, one at a time, and looks for an exact daughter at step 151. |
| `deleted_instruction.py` | Deletes one instruction. |
| `count_instructions.py`, `track_instructions.py` | Follow the instructions through the loop. |
| `colony.py`, `other_loops.py`, `scars.py` | A growing colony, loops of other sizes, and how long harmless damage stays visible. |
| `quine.py` | The program that prints itself, with damage in three places. |

The rule table comes from [Golly](https://golly.sourceforge.io/) (`Langtons-Loops.table`) and belongs in `data/`. `table_check.py` also needs the text of the [paper](https://www-users.york.ac.uk/~gt512/BIC/langton84.pdf) as `data/langton84.txt`.

**Result:** of 658 changes 33 still give a perfect second loop. The counts in the post were made with the engine of its figure, which is written in TypeScript. These scripts are the second implementation used to check them.
