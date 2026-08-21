# Roomful 🪑

**Put your idea in a room full of customers.**

Roomful is a deliberately small open-source experiment for creating **AI-simulated customer perspectives** and talking to them like a tiny focus group.

You define the audience. Roomful creates a varied room of stateful participants and lets you ask follow-up questions, pricing scenarios, objections and future-product questions without silently replacing your target customer with an AI analyst's preferred audience.

> Roomful is directional simulation, not human research data. Use it to discover hypotheses and questions worth testing with real customers.

## V0

- 4–8 generated customer personas
- city / age / income / recruitment criteria
- persistent participants across follow-up questions
- limited participant-to-participant reaction in each round
- starter prompts for first reaction, objections, pricing and future direction
- downloadable JSON transcript
- optional access-code gate for a private hosted beta
- no analyst agent, no TAM report, no SaaS machinery

## Existing engine, not reinvention

Roomful uses [Microsoft TinyTroupe](https://github.com/microsoft/TinyTroupe) v0.7.0 for persona generation, memory and conversation. The discussion protocol is informed by the staged-moderation approach in [KU Leuven FocusAgent](https://github.com/AriaXR/FocusAgent), without embedding a second agent runtime.

## Run locally

Requires Python 3.10+ and an OpenAI API key (or TinyTroupe's Azure OpenAI configuration).

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
export OPENAI_API_KEY="..."  # Windows PowerShell: $env:OPENAI_API_KEY="..."
streamlit run app.py
```

Optional private-beta gate:

```bash
export ROOMFUL_ACCESS_CODE="your-code"
```

## Deploy quickly

The app is intentionally a single Streamlit entry point. Point Streamlit Community Cloud (or any Python host) at `app.py`, then add `OPENAI_API_KEY` and optionally `ROOMFUL_ACCESS_CODE` as secrets/environment variables.

## Architecture

See:

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- [`docs/BUILD_ORDER.md`](docs/BUILD_ORDER.md)
- [`docs/RESEARCH_NOTES.md`](docs/RESEARCH_NOTES.md)

## Licence

MIT. TinyTroupe and FocusAgent have their own upstream licences and notices; Roomful does not claim ownership of those projects.
