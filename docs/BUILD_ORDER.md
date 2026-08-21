# Build order

## V0 — one useful room

Already represented in the first implementation:

1. User describes the stimulus and intended customer.
2. Optional recruitment criteria: city, age, income, extra constraint.
3. TinyTroupe generates 4–8 deliberately varied stateful participants.
4. Roomful shows the people before any discussion begins.
5. User asks the room a question or uses a simple scenario starter.
6. Participants answer in character and can react to a few comments already made in the round.
7. The same people persist for follow-up questions during the session.
8. Transcript exports as JSON.
9. Optional invite code gates the hosted beta.

## V0.2 — make intake smarter

Only after V0 works end-to-end:

- infer city / age / income / user type when explicitly stated in the original request
- ask only for genuinely missing recruitment fields
- allow 'not relevant' for each field
- preserve the exact input and show what was inferred

This should be one structured intake call, not a research agent.

## V0.3 — better qualitative modes

Add research-method templates as small skills, not new agent architectures:

- concept reaction
- moderated focus-group guide
- pricing discussion
- feature / future-direction scenario
- forced choice between two concepts
- monadic A/B rooms

## V0.4 — challenge button

Explicitly user-triggered counterfactuals:

- different audience
- different geography
- more skeptical room
- lower/higher purchasing power
- competitor price cut
- alternative positioning

The original room and transcript remain untouched.

## Later — different simulation engines

Only when there is user pull:

- OASIS for social-feed / online-behaviour simulation
- browser agents for website task behaviour
- retail / shelf environments for physical GT scenarios
- repeated rooms for theme stability across independent samples

Do not force these into the core `Roomful` abstraction prematurely.
