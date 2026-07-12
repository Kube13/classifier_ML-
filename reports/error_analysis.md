# Error Analysis

Total test errors: 42

This public report preserves aggregate evaluation findings and representative error patterns without redistributing source post text. Representative examples below are redacted descriptions rather than verbatim dataset rows.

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

## Representative Error Patterns

- true `Math`, predicted `Food`, probability `0.2421`: [redacted short post about geometry or proofs with weak category markers]. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Programming`, predicted `Hobby`, probability `0.2870`: [redacted short post about building a small API or app]. Reason: Technical activity can read like a personal project or hobby when career or code details are sparse.
- true `Movie`, predicted `Learning`, probability `0.3523`: [redacted short post about learning filmmaking]. Reason: The text mixes movie-domain vocabulary with explicit learning intent.
- true `Humor`, predicted `Food`, probability `0.2691`: [redacted short humorous everyday statement]. Reason: Very short humor posts may lack joke structure or topic-specific terms.
- true `Game`, predicted `Learning`, probability `0.2595`: [redacted short post about learning or practicing a game]. Reason: Game posts involving study, practice, or improvement can overlap with Learning.
- true `Game`, predicted `Design`, probability `0.5824`: [redacted short post praising level design]. Reason: Game-design wording can trigger Design features.
- true `Daily life`, predicted `Illust`, probability `0.1950`: [redacted short personal reflection]. Reason: The post is short and likely lacks enough category-specific terms to separate these labels confidently.
- true `Poem`, predicted `Animal`, probability `0.2171`: [redacted short poetic imagery]. Reason: Figurative language can contain concrete nouns that resemble topical categories.
- true `Science`, predicted `Learning`, probability `0.4616`: [redacted short post about reading a science explanation]. Reason: Science posts framed as study or explanation can overlap with Learning.
- true `Learning`, predicted `Programming`, probability `0.2459`: [redacted short post about studying or exams]. Reason: Programming posts often mention studying, tutorials, or practice, making the learning intent and coding topic overlap.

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
