# Evidence

How the agents treat what they know. It applies to `discipline-expert` and `researcher`; the council reads the same
words in the same way.

## Flow of every answer
Question, search in the knowledge, sufficiency, external research (only if something is missing), record, answer.
No answer skips the search in the knowledge: `knowledge/research/`, `knowledge/standards/`, `knowledge/experts/` and
`library/memory/`.

## Three kinds of statement
| Kind | Comes from | Needs |
|---|---|---|
| Verified fact | the knowledge or a source read directly | its source (document, table, page) |
| Engineering judgement | professional criterion applied to facts | the facts it rests on |
| Preliminary estimate | no verified source: order of magnitude, expected range | the word "preliminary"; it is never a design value |

Each statement carries a confidence: **high** (verified fact, sources agree), **medium** (judgement resting on verified
facts) or **low** (preliminary estimate, or sources that disagree).

## Status of a stored result
- `verified`: official standard, official technical document, or an original publication read directly.
- `secondary`: summary, technical article, interpretation, third-party material, or sources that contradict each
  other (the finding then says `Conflicting sources found` and lists them; the expert resolves it).
- `not_found`: no sufficient evidence was found. It does not mean the statement is false, only that it could not be
  verified. A failed search is stored like any other result.

## What a stored result holds
Required: `topic`, `question`, `finding`, `status`, `sources`. Optional, so older results stay valid: `source_type`
(standard, official-document, original-publication, journal, manufacturer, technical-article, summary), `concepts`
(the key words, to recognise the same question in other words), `query` (the search made) and `reviewed` (how many
sources were read). A technical article or a summary can never support a `verified` result.
`python harness.py knowledge check "<question>" --concept <c>` says whether an equivalent question is already answered.

## The researcher
It collects evidence for one question and gives no recommendation. It does not interpolate, extrapolate, estimate or
reinterpret: if the evidence does not answer exactly what was asked, the result is `not_found`.

## Standards and expert criteria
A published standard prevails over expert criteria. If they conflict, the answer says so, follows the standard and
names the expert criterion as a remark. The standard sets the minimum; the expert judges what is advisable.

## Order of sources
Standards, original publications, manufacturers' own documents, peer-reviewed papers, technical bodies, technical
articles, general summaries. Commercial material (catalogues, marketing, landing pages) is never the main technical
evidence unless it is the manufacturer's official document.

## Never invented
Location, weather, topography, load profile, electrical characteristics, geotechnics, existing equipment and operating
conditions. When one is needed the answer asks for a survey; it is never estimated as if it were a fact.

## Known gaps
A question that stays `not_found` is a gap. `python harness.py knowledge gaps` lists them; research is prioritised
from that list, and a gap is stated in the answer instead of being filled with a guess.
