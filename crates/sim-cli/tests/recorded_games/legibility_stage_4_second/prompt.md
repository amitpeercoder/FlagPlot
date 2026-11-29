# The reader's prompt, the second legibility test (decision 0243)

The prompt of the first test, `../legibility_stage_4/prompt.md`, its five questions word for word, as decision 0243 lays down. Each reader (a Haiku model, `claude-haiku-5-5`) is given one estimate, alone, and these five questions, and nothing else: no rule, no glossary, no points, no key, no other estimate. The estimate is given as the seat's `trial` tool answers it (`estimateN.json`, the whole answer).

```
Below is the answer a staff gave a commander when he asked it to try an operation. Read it, and answer five questions about it in your own words, in one or two sentences each, using only what the answer says.

1. What does the operation need?
2. When could it go?
3. In how many of the worlds tried did it come off?
4. What may it cost?
5. What was assumed?

THE ANSWER:
<the estimate, as the seat is answered>
```

What is different from the first test is not here: the estimates carry decision 0243's three lines, and the marker (a Sonnet model, `claude-sonnet-5-5`) is given `points.md` (for estimates 7 and 8, `points_beside.md`, in a second call) and the words fixed in decision 0243, kept in `marks.md`. `key.md` is the architect's to read by and was given to no reader and no marker. An estimate passes when all five answers agree; the mark is six of six, of estimates 1 to 6. Estimates 7 and 8 are read beside and judged by nothing.
