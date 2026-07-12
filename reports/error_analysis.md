# Error Analysis

Total test errors: 42

## Most Common Confusions

| True | Predicted | Count |
| --- | --- | ---: |
| Game | Sports | 3 |
| Anime | Movie | 2 |
| Poem | Animal | 2 |
| Science | Learning | 2 |
| Daily life | Food | 1 |
| Daily life | Illust | 1 |
| Daily life | Learning | 1 |
| Food | Design | 1 |
| Game | Design | 1 |
| Game | Learning | 1 |
| Humor | Animal | 1 |
| Humor | Food | 1 |
| Humor | Learning | 1 |
| Humor | Sports | 1 |
| Illust | Design | 1 |
| Illust | Hobby | 1 |
| Job hunting | Daily life | 1 |
| Job hunting | Design | 1 |
| Learning | Daily life | 1 |
| Learning | Programming | 1 |

## Representative Errors

- true `Math`, predicted `Food`, probability `0.2421`: Geometry proofs make me overthink. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Programming`, predicted `Hobby`, probability `0.2870`: Built a small API with FastAPI today. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Movie`, predicted `Learning`, probability `0.3523`: I want to learn filmmaking basics. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Humor`, predicted `Food`, probability `0.2691`: Every day I wake up and choose chaos. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Game`, predicted `Learning`, probability `0.2595`: Learning to play chess online—it's addictive! Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Game`, predicted `Design`, probability `0.5824`: This level design is genius. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Daily life`, predicted `Illust`, probability `0.1950`: Feeling proud even if nobody knows. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Humor`, predicted `Animal`, probability `0.3021`: Me: I’ll sleep early. Also me at 3AM: 🧠✨. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Poem`, predicted `Animal`, probability `0.2171`: Silent street lights hum, dawn yawns awake [augmented 41] Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Movie`, predicted `Music`, probability `0.3860`: Cinema visuals were stunning. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Music`, predicted `Learning`, probability `0.2670`: Trying to learn music theory basics. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Game`, predicted `Sports`, probability `0.5378`: Watching esports highlights right now. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Humor`, predicted `Sports`, probability `0.2726`: Coffee is my personality now. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Daily life`, predicted `Food`, probability `0.4414`: I walked outside and the sky looked unreal. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Science`, predicted `Learning`, probability `0.4616`: Physics article explained superconductors at room temp hopes [augmented 42] Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Music`, predicted `Food`, probability `0.1422`: Concert videos make me want to travel. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Programming`, predicted `Humor`, probability `0.2966`: Debugging a 'NoneType has no attribute' again 😂 Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Learning`, predicted `Daily life`, probability `0.3050`: Trying the Pomodoro method again. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Math`, predicted `Science`, probability `0.3088`: Learning about vectors and matrices. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Other`, predicted `Daily life`, probability `0.1741`: Testing the system again. Reason: Brief personal updates with few topical markers can fall between routine diary content and miscellaneous content.
- true `Daily life`, predicted `Learning`, probability `0.1938`: Today felt heavy but I’m still here. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Sports`, predicted `Game`, probability `0.3205`: Following Serena Williams highlights from the Wimbledon tournament Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Programming`, predicted `Science`, probability `0.3767`: Deployed a tiny app and it actually works! Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Job hunting`, predicted `Daily life`, probability `0.2488`: Networking event was nerve-wracking but worth it. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Anime`, predicted `Movie`, probability `0.4185`: Manga chapter ending was brutal. Reason: Anime films and posts about watching animated media can carry both movie and anime cues.
- true `Sports`, predicted `Anime`, probability `0.2104`: Goalkeeper saves were insane. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Learning`, predicted `Programming`, probability `0.2459`: Studying for exams and my brain is melting. Reason: Programming posts often mention studying, tutorials, or practice, making the learning intent and coding topic overlap.
- true `Science`, predicted `Learning`, probability `0.3780`: Learning about DNA and genetics today. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Job hunting`, predicted `Design`, probability `0.2781`: Networking feels awkward but necessary. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Game`, predicted `Sports`, probability `0.4791`: Which game should I play this weekend? Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Food`, predicted `Design`, probability `0.2568`: Which is better: tea or coffee? Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Music`, predicted `Poem`, probability `0.4701`: Late-night rain + music = peace. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Anime`, predicted `Movie`, probability `0.3053`: Rewatching classics feels nostalgic. Reason: Anime films and posts about watching animated media can carry both movie and anime cues.
- true `Poem`, predicted `Animal`, probability `0.2454`: My shadow knows my secrets. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Poem`, predicted `Learning`, probability `0.2739`: Stars listen when words can’t speak. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Illust`, predicted `Design`, probability `0.1602`: Need critique on my composition. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Science`, predicted `Math`, probability `0.4982`: Trying to understand gravity better. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Humor`, predicted `Learning`, probability `0.2118`: Brain: do it tomorrow. Tomorrow: who are you? Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Game`, predicted `Sports`, probability `0.2143`: Watching speedruns is so inspiring. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Programming`, predicted `Food`, probability `0.1772`: Today’s task: make my model predict 20 labels. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.

## Required Overlap Review

| Label pair | Observed test errors | Notes |
| --- | ---: | --- |
| Anime / Illust | 0 | Both labels can involve illustrated visual media; short posts may not say whether the subject is a show/franchise or the act/style of illustration. |
| Programming / Learning | 1 | Programming posts often mention studying, tutorials, or practice, making the learning intent and coding topic overlap. |
| Hobby / Game | 0 | Game playing can be described as a recreational activity, so generic leisure language can resemble Hobby. |
| Daily life / Other | 1 | Brief personal updates with few topical markers can fall between routine diary content and miscellaneous content. |
| Movie / Anime | 2 | Anime films and posts about watching animated media can carry both movie and anime cues. |
| Job hunting / Programming | 0 | Technical job-search posts often include coding-role vocabulary. |
| Job hunting / Learning | 0 | Interview preparation and skill-building posts can look like either career search or learning content. |

These overlaps should be reviewed manually before public claims are made, especially for categories that can be topical (`Programming`, `Anime`, `Movie`) or intent-based (`Learning`, `Hobby`, `Job hunting`).