# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.
module 1-  the architecture startts with user then chat agent , then guardrails ,    and then agents loop while using llms apis works as knowledge hand book, with human in loop, and then  output.

    module 3A -  The request goes through the guard first, which is a pattern check on the message text. If it passes, it hits the agent, which calls Gemini and has tools it can use. I built the guard and wired it into the request flow; the agent loop itself was given as a starter.

    module 3B - User sends message, guard checks it, then the agent runs as a graph: model step, then tool step, then a check on how many calls were made. The agent can call Gemini, search the handbook, and check claims. I built the agent wiring and the claims tool, the graph structure came from the starter.

    module 4-didn't add a new service. The rule card is just a JSON file that the claims tool reads when it runs, so the agent flow stayed the same — guard, agent, tool, response. I built the tool that loads the card and applies it; the file format and the starter server were given.

     Module 5- added a state and a link, not a new service. A claim sits in a state field (waiting, then approved or rejected), and the approval link carries a signature. I built the state transitions and the approval endpoint; the storage layer was given.

     module 6- By the end it's one server, one agent, and the tools we built: handbook search, claims check, and the approval step. The chat page sends the message, handle() runs the guard, then the agent loop calls Gemini, then the answer goes out. I wired the pieces together and added the eval report; the server skeleton came from the starter.






2.
module 2- the AI only answers from handbook passages we give it. We search for relevant rules show them to Gemini, and cite which rules it used. If Gemini mentions FIN-099 but search didn't find it, we filter it out - only real rule IDs appear as sources so finance team can verify.

    module 3A -  We block any message that contains a staff ID pattern like EMP-1234 before the AI even runs. The refusal message is returned directly, no API call made. I wrote the guard regex myself, the refusal response format was given.

     module 6- Every answer has to quote a rule ID that actually came back from the search, and the code strips out any ID the search didn't return, so FIN-099 can't show up as a source. On top of that I ran a small set of questions with expected rule IDs and checked the output against them. My eval report had around 8 or 9 questions in it.




3.
 module 3B -The claims tool doesn't accept employee IDs as input, so it can't be asked to pull someone else's data. There's also a 4-call limit on the agent, so it can't loop forever. The guard from 3A still runs first, so staff IDs in the message never reach the model.

     module 4-The tool can't decide a claim on its own. It reads the limits from the rule card, finds the matching rule, and only hands back a decision for a human manager to approve. Also if the limit isn't in the card, it refuses instead of guessing. I wrote the lookup part, the approval step was given.
     
     Module 5- The agent can't approve or reject a claim. It can only move a claim from waiting to "needs approval", and a manager has to click the signed link. And the state machine blocks going backwards, so a rejected claim can't be flipped back to waiting. I wrote the transition check, the rejection path was in the starter.

     module 6-Everything stacked: the guard blocks staff IDs before any AI call, the claims tool has no employee-ID input, the agent stops at 4 calls, the decision comes from the rule card and not the model, and a manager has to approve. I built the claims tool and the limits check; the full version adds an allow-list of tools.



4. 
module 1 -We retry up to 3 times with exponential backoff 1s, then up to 4s wait. the  handles this automatically. After 3 failures, we raise GeminiAPIError.This keeps the service reliable without exposing technical errors to employees.







5. 
module 1 : Only the employees message text and a system instruction go to Gemini -no personal data, no employee IDs. The API key stays in .env

      Module 5-The manager's approval goes to the server, not to Gemini. The signature is a hash of the claim ID plus a secret from .env, so the model never sees the secret and the asker's identity is never taken from the message text.






6.
 module 2 : We use cosine similarity for semantic search. Each handbook rule becomes a vector (list of numbers from embedding). Questions also become vectors. We find rules with smallest cosine distance (most similar direction). Score = 1 - distance, so 1.0 means perfect match, 0.0 means unrelated.

    module 3A -  The guard is basically a regex pattern match. Simple but fast, and no wording can sneak past it because it checks the raw input before anything else happens.

    module 3B -  The agent is a graph, not a free loop. Model step, tool step, conditional edge that checks the call count. This means the path is fixed and testable. The claims tool itself uses a set of claim IDs for fast lookup.

    module 4-  Two things. The rule card is a decision table read from a file, so changing a limit means editing the file, not touching code. The duplicate check builds a set of (vendor, date) pairs from that employee's earlier claims, so each check is one lookup no matter how many claims are stored.

    Module 5-  The claim's life is a state machine — allowed moves are listed, anything else is refused. The exactly-once part is one conditional update: the row is only changed if it is still in the waiting state, and the signature on the link is checked first. First click wins, a tampered link gets refused.
   



7.
module 1 :Shows real token counts from Gemini (like 44 input + 38 output = 82 total) in about 1.5 seconds. LangSmith calculates exact cost.

module 2:  Now it takes about 1 second to search the handbook and 1.5 seconds for Gemini to reply, so around 2.5 seconds total. It costs more tokens now because we send handbook passages along with the question, usually around 800 tokens instead of 80. LangSmith tracks the exact cost

      module 3A - The guard adds almost nothing, maybe a few milliseconds. The real cost is still the Gemini call. I checked the timing under the reply and it didn't noticeably change from Module 2.

      module 3B -  Now it's 2-3 AI calls per question, so around 2-3 seconds and more tokens. LangSmith shows the per-request cost in the trace. The claim check adds some time but not much since it's just a local lookup.

      module 4-  This part is almost free time-wise because it's all local — file read and set lookup, no extra AI call. The AI cost only goes up if the agent asks a follow-up after getting the decision back. I'd check LangSmith for the exact number, mine was still around the Module 3b figure.

      module 6-A single question is now 2 to 3 AI calls because the agent may search and then check a claim, so it's roughly 3 to 4 seconds end to end and closer to 800 to 1000 tokens. LangSmith shows the per-request cost in the trace, and I put the cost and latency lines in the eval report.




8.
module 1 : Built callgemini() function with retry logic. Followed GUIDE: requirements, plans, code, tests, commit. Everything else was given.

  module 2 :I built three pieces. First parses the handbook into 12 separate rules. Second searches those rules when someone asks a question and returns the closest 5. Third checks which rule IDs Gemini mentions and filters out any fake ones. Used the same GUIDE process - made requirements, plans, then coded and tested everything.

  Module 5-  I built the state machine and the signed approval link. Followed the same GUIDE order — requirements, plan, code, test, commit. One Kiro suggestion I rejected was putting the approval check inside the agent loop; I kept it on the server instead, because a tool shouldn't be the thing guarding money.

   module 6- I built the callGemini retry function in Module 1, the handbook parser, search and rule-ID filter in Module 2, the guard and claims tool in 3a/3b, the rule card and duplicate check in Module 4, the state machine and signed link in Module 5, and the wiring plus evals in Module 6. Everything else was given as starters, and I tagged each module in git. One Kiro suggestion I turned down was letting the agent write its own SQL; I kept the fixed tools instead because it's harder to control.