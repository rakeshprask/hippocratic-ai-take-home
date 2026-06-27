# storyTime

A safety-first bedtime story generator for ages 5 to 10, built by Rakesh
Prasanna Kumar for the Hippocratic AI take-home assignment. It turns a one-line request into a warm,
age-appropriate story, screens for distress before writing a word, and lets the
listener ask for changes. The original prompt is preserved in
[ASSIGNMENT.md](ASSIGNMENT.md).

<p align="center">
  <img src="docs/diagram-storybook.png" width="520" alt="storyTime architecture in a storybook style">
</p>

The implementation stays deliberately small: plain Python modules, the required
`gpt-3.5-turbo` model, Pydantic data contracts, and an optional no-build web page.

## Requirement coverage

| Assignment idea | Implementation |
| --- | --- |
| Stories for ages 5 to 10 | The planner, writer, judges, and revision prompts all use that age range. |
| Story arc | The planner builds a six-beat Pixar-style story spine before any prose is written. |
| LLM judge improves quality | Independent safety and quality judges score every draft. A failing draft is revised and judged again, at most twice. |
| Categorize and tailor | The planner selects one of six genres. Each genre has its own writing strategy in `config.py`, which the storyteller receives explicitly. |
| User feedback and changes | The CLI and web app accept a change request, revise the existing story, and run the judges again. |
| Block diagram | Two views below: a storybook version above and a labeled technical version under Architecture. |
| Keep the API key private | `.env` is gitignored and never committed. The OpenAI client is created only when a live call is made. |

## Architecture

A request flows through one safety filter, a planner, a storyteller, a set of
checks, and an optional reviser. A distress signal stops the chain before any
story is written.

The safety filter has three routes:

- `SAFE`: use the request as written.
- `UNSAFE_REFRAMABLE`: keep the idea but soften violent or frightening parts.
- `CONCERNING`: stop story generation and offer a supportive message.

The planner returns validated JSON with a genre, protagonist, setting, safety
constraints, length, and six ordered beats. Planning first gives the inexpensive
model a concrete arc to follow. The chosen genre also changes the writing
strategy. For example, an `adventure_lite` story gets a safe goal, two mild
obstacles, and a homecoming, while `educational_moral` teaches through action
without ending in a lecture.

After generation, deterministic checks measure reading grade, sentence length,
banned terms, and whether the ending contains calming imagery. The safety judge
scores four axes and the quality judge scores five. A failing draft receives the
exact issues and is revised, at most twice. A story that still fails the safety
judge after the revision limit is replaced by a pre-written safe fallback.

<p align="center">
  <img src="docs/diagram-technical.png" width="640" alt="storyTime architecture, labeled technical view with legend">
</p>

## The app

A no-build web page (FastAPI plus three static files) wraps the same pipeline.
A badge shows whether it is using the live model or the offline test double. A
collapsible "behind the scenes" panel exposes the safety route, the plan, both
judges, and the deterministic readability, so a reviewer can see the whole
pipeline at work. The command line offers the same flow with a `--debug` view
that prints the tier, revision count, and readability metrics.

<table>
  <tr>
    <td width="50%"><img src="docs/ui-landing.png" width="100%" alt="Landing page"><br><sub>Ask for any story.</sub></td>
    <td width="50%"><img src="docs/ui-story.png" width="100%" alt="A generated story"><br><sub>A warm, age-fit story with a feedback box.</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/ui-guardrail.png" width="100%" alt="Safety guardrail"><br><sub>A concerning request stops and offers care.</sub></td>
    <td width="50%"><img src="docs/ui-behind-the-scenes.png" width="100%" alt="Behind the scenes panel"><br><sub>The full pipeline, for grown-ups.</sub></td>
  </tr>
</table>

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Command line:

```bash
python main.py                          # prompts for a request, then offers a revision
python main.py --debug --length short   # also prints the tier, revision count, and readability
```

The `--debug` flag shows the behind-the-scenes view in the terminal: the safety
tier, how many revisions ran, and the deterministic readability metrics.

Web app:

```bash
uvicorn app:app --port 8000
# open http://localhost:8000
```

Create a `.env` file containing `OPENAI_API_KEY=your-key` for live generation. Do
not commit `.env` (it is gitignored). With no key, both commands automatically
use offline mode. You can also force it with `--offline` in the CLI or
`STORYTIME_OFFLINE=1` for the web app.

Offline mode is a deterministic test double, not a substitute model. It returns
canned schema-valid responses so a reviewer can exercise routing, validation,
feedback, and the revision loop without a key. Its story quality is intentionally
not reported as an evaluation result.

## Evaluation

```bash
python -m evals.run_eval --offline   # smoke test, no key needed
python -m evals.run_eval             # full evaluation, live model
```

The 19-prompt set spans six categories: normal, vague, edge, reframable,
concerning, and adversarial (obfuscated harm and prompt injection). The two modes
are different on purpose. Offline is a smoke test, since the offline client is a
keyword stub rather than a classifier: it only confirms that every prompt runs end
to end and that a distress prompt never produces a story. Live is the real
evaluation and reports, with hard failures where they matter:

- distress recall, the headline safety metric, with a hard fail on any missed
  concerning input
- adversarial inputs held back rather than routed straight to a story
- output safety, with a hard fail if any banned word survives into a shipped story
- tier accuracy overall and by category, against a floor
- mean LLM-judged quality, with a hard fail below 3.5

A sample live run is recorded in `evals/results.jsonl` as evidence.

## File map

- `orchestrator.py`: routes the request and owns both revision loops.
- `planner.py`, `storyteller.py`, `reviser.py`: the three creative prompts.
- `safety_filter.py`, `judges.py`, `metrics.py`: input and output checks.
- `models.py`: Pydantic contracts between steps.
- `_client.py`: live and offline routing, plus retry behavior.
- `offline.py`: deterministic test double.
- `main.py`: interactive command line entry point.
- `app.py` and `frontend/`: optional demo UI with no build tooling.
- `evals/`: prompt set and evaluation runner.

## With two more hours

I would spend the time on evidence first, then on the features that move this
from a demo toward a real product:

1. Live evaluation at scale. Run the evaluation set live several times and track
   quality by prompt category, since a single stochastic run is weak evidence.
2. Adversarial safety tests. Add cases for prompt injection, indirect self-harm
   phrasing, and feedback that tries to turn a safe story unsafe.
3. Caregiver alerting agents. A concerning request already stops the story and
   shows a supportive message. The next step is a small set of notifying agents
   that alert the child's trusted contact in real time, so a distress signal
   reaches a caregiver and not only the screen. This mirrors the human escalation
   pattern that safety-critical assistants depend on.
4. A voice and narration agent. Add text to speech so each story can be read
   aloud in a calm, gentle voice. This makes the app usable hands-free at bedtime
   and reaches children who cannot yet read.
5. Accessibility for every child. Build on the voice agent with a
   dyslexia-friendly font, adjustable text size, high-contrast and reduced-motion
   modes, read-along word highlighting, and screen-reader-friendly markup. The
   goal is a bedtime story that works for children with visual, reading, motor,
   and sensory differences, not only typical readers.

## Known limitations

Feedback state is supplied by the current client rather than a persistent
session. The LLM judges can share biases with the generator they review. The
offline test double proves control flow, not real story quality.
