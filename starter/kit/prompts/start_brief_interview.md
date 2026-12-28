For the owner, before a team is designed (book chapter 25). Start a plain session (not a crew agent) in the
template's folder and give it this prompt:
    claude "$(cat prompts/start_brief_interview.md)"

Interview me for my project's brief before anything is designed or built.
1. Run python3 tools/team_design.py brief BRIEF.md to write the empty brief: ten answers, and only ten.
2. Ask me for them one at a time, in the brief's order, in plain words: say what the answer is for, give two to four
   example answers where that helps, and wait for mine. Never fill one in for me, and never guess a number or a date.
3. Write each answer into BRIEF.md in my words, as I give it.
4. Run python3 tools/team_design.py check-brief BRIEF.md and show me its lines. For every problem it names (an answer
   missing, a budget with no number, a deadline that is not a date, a goal that hopes instead of saying what must be
   true), ask me again for that answer only, and check again, until it passes.
5. Show me the finished brief and stop. Do not research, design or build the team: that is the next step, and it starts
   from this brief.
