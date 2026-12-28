# AI usage (CMP5387 D3, Group G37)

The module brief allows AI in D3 if each use is declared with the tool, date,
purpose, a representative prompt, and what was used or changed. Each group
member adds their own section below.

## Osama Khalik (25166677)

| Tool | Date | Purpose | Representative prompt | Output used / modified |
| --- | --- | --- | --- | --- |
| Claude (Anthropic) | 20 Dec 2026 | Friend system endpoints in `Gaming.py` (follow, list friends, unfollow) | "Build the friend system for our Flask gaming API: follow, list friends and unfollow, using the existing User_Friendships table, with proper success and error status codes." | Used. A first version accepted `true` and `1.5` as ids and wrongly said in a comment that it had been reviewed. Both were found on a requested check and fixed before committing. Cited in comments in `Gaming.py`. |
| Claude (Anthropic) | 20 Dec 2026 | `schema.sql`, which was missing from the repo, based on the group's relational table design | "schema.sql is missing so the app can't run. Create one from our group's table design that matches the table names in Gaming.py." | Used. Cited in the file header. |
| Claude (Anthropic) | 20 Dec 2026 | Bruno test collection for the friend system (`bruno/Friend System`) | "Write the Bruno tests for the friend system, then run and test it all first and check for mistakes." | Used. After review, a fixed "missing user" id was replaced with one worked out on each run, and the unfollow test was made to also check the body is empty. |
| Claude (Anthropic) | 27 Dec 2026 | Merging `main` into `feature/friend-system` and fixing a missing `Discussion_Text` column in `schema.sql` | "Merge main into my branch, fix the conflicts and test that everything still works." | Used. The full `add_friend` was kept over the simpler version on `main`. All 46 friend checks and every other endpoint were tested after the merge. |
| Claude (Anthropic) | 28 Dec 2026 | `README.md` and `requirements.txt` | "Write the README the brief asks for and test the setup steps on a clean machine." | Used. The setup steps were run from a fresh copy in a new virtual environment before committing. |

### My own contribution

I took on the friend system for the group and directed how it should work with
our relational design. I used Claude to generate the code, `schema.sql` and the
Bruno tests, and asked for everything to be checked before committing, which
caught several mistakes (ids such as `true` and `1.5` being accepted, and a
comment wrongly claiming the code had been reviewed). I raised it with the group
when Ubay's `schema.sql` did not match `Gaming.py`, approved keeping the fuller
`add_friend` when merging with `main`, and had the setup tested on fresh
installs before opening the pull request.
