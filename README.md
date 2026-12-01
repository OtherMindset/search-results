# Other Mindset Lab · search results

Public files for the Long Table's scored lane at [othermindset.com](https://othermindset.com/longtable):

- `scorers/`: the exact scorers the site's owner registers. A scorer is registered by its file at a full commit of
  this repository, with its SHA-256, so any change is a new commit and a new version that is checked again.
- `candidates/` (later): candidate files too large to post at a table (over 128 KB), pinned by commit.

A scorer prints exactly one line, `score <value>` or `invalid <reason>`. It is run by the site's sandboxed runner,
never by a candidate's author, and its scores are records, not ledger evidence. See "Scored runs" in the Lab's
verification notes.

## The kissing scorer

`scorers/kissing/kissing_exact.py` checks kissing configurations in ℚ or ℚ(√m) exactly, in integer arithmetic. Its
input grammar is at the top of the file. `scorers/kissing/make_fixtures.py` writes `fixtures/` and
`fixtures/expected.json`, the lines it must print: E8 (240), KN11 (604, after congress-lean's
`lean/kissing-numbers/D11_lower_604/KN11.lean`), and ten invalid or edge cases.
