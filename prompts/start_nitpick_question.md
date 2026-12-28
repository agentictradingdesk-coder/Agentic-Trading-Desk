Read the question of work/<study>/ cold, before any work is done on it.
1. Run: python3 tools/check_question.py work/<study>
2. Read work/<study>/QUESTION.md, docs/CONVENTIONS.md and AGENTS.md, and nothing else of the study: you are the reader
   who was not there. A point the conventions settle is not an item.
3. For every word or step that two careful readers could take two ways, write one item: the word; reading A; reading B;
   whether the answer could change between them (yes, no, or cannot tell). Look hardest for what the program cannot see:
   words not on its list, a time with no start, a measure with no window, a comparison that is not like with like.
4. Write work/<study>/checks/nitpick_question_<date>.md. Do not answer your own items and do not change QUESTION.md:
   the owner decides.
Hand back: the path of your file and how many items could change the answer.
