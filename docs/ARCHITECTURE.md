# Roomful architecture

## Product rule

Roomful does one thing first: create a small room of plausible simulated customers from the audience the user specifies, then let the user talk to them.

The system must **not silently correct, retarget, or optimise the user's audience definition**. A later counterfactual mode may challenge assumptions, but only when explicitly requested.

## V0 flow

```text
Idea / stimulus
    +
Audience screener
(city, age, income, extra criteria only when useful)
    |
    v
TinyTroupe TinyPersonFactory
    |
    v
4–8 stateful TinyPerson participants
    |
    v
Roomful discussion protocol
(sequential turns + limited peer context)
    |
    v
Interactive transcript + JSON export
```

## Why TinyTroupe

TinyTroupe already owns the difficult primitive we need: detailed stateful people, demographic population generation, varied sampling, memory and conversational actions. Roomful should not invent another persona engine.

Pinned dependency: `microsoft/TinyTroupe` v0.7.0 (MIT).

Upstream: https://github.com/microsoft/TinyTroupe

## Why FocusAgent is a reference, not a dependency

KU Leuven's FocusAgent is useful evidence for the interaction pattern: staged focus-group discussion, moderator prompts and reflection reduce repetitive or irrelevant multi-agent conversation. Its public code is MIT licensed, but it is a 2024 research prototype with its own web application and simulation stack.

Rather than embed a second agent runtime, Roomful keeps those moderation ideas as a thin prompt/protocol layer over TinyTroupe.

Upstream: https://github.com/AriaXR/FocusAgent

## Replaceable boundaries

`roomful/models.py`
: User-supplied room definition. No vendor-specific types.

`roomful/engine.py`
: Adapter around the persona runtime. If TinyTroupe is replaced later, the Streamlit UI should not care.

`app.py`
: Thin interaction shell. No research logic beyond presenting the room and collecting questions.

## Hosting

V0 is intentionally deployable as a single Streamlit application. Set `ROOMFUL_ACCESS_CODE` to make a hosted beta accessible only to people who have the code. This is lightweight gating, not enterprise authentication.

## Non-goals for V0

- no analyst agent
- no automatic TAM or competitor research
- no synthetic-user accuracy claims
- no CRM or database
- no billing
- no multi-tenant SaaS architecture
- no hidden retargeting of the user's audience
