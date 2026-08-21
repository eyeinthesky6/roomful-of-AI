from __future__ import annotations

from typing import Any

from roomful.models import RoomSpec


class RoomfulEngineError(RuntimeError):
    pass


def _tinytroupe():
    try:
        from tinytroupe.factory import TinyPersonFactory
    except Exception as exc:
        raise RoomfulEngineError(
            "TinyTroupe is not available. Install requirements.txt before running Roomful."
        ) from exc
    return TinyPersonFactory


def build_room(spec: RoomSpec) -> list[Any]:
    """Generate a deliberately varied room from the user's stated audience."""

    if spec.room_size < 3 or spec.room_size > 12:
        raise RoomfulEngineError("Room size must be between 3 and 12 people.")

    TinyPersonFactory = _tinytroupe()

    additional_spec = """
    Treat the supplied demographic data as recruitment criteria, not as a hint
    that participants should like the idea being discussed.

    Within those criteria, create meaningfully different people. Vary, where
    plausible: spending power, price sensitivity, technology comfort, current
    alternatives, trust, routines, risk tolerance, brand loyalty, openness to
    new products, skepticism, decisiveness, social influence and willingness to
    switch behaviour.

    Do not create a room of uniformly enthusiastic early adopters. Include
    plausible rejectors, indifferent people, fence-sitters and enthusiasts.
    Keep every person internally coherent with their age, income, occupation,
    location, responsibilities and habits.
    """

    context = f"""
    Roomful is creating a small simulated customer discussion.
    The stimulus that will later be shown to participants is:

    {spec.idea}

    Participants are not advisers. They are customers or users reacting from
    their own circumstances.
    """

    factory = TinyPersonFactory.create_factory_from_demography(
        demography_description_or_file_path=spec.demography(),
        population_size=spec.room_size,
        additional_demographic_specification=additional_spec,
        context=context,
    )

    people = factory.generate_people(
        number_of_people=spec.room_size,
        parallelize=True,
        verbose=False,
    )

    people = [person for person in people if person is not None]
    if len(people) < 3:
        raise RoomfulEngineError(
            "The persona engine produced too few usable participants. Try creating the room again."
        )
    return people


def persona_card(person: Any) -> dict[str, str]:
    occupation = person.get("occupation")
    if isinstance(occupation, dict):
        occupation_text = occupation.get("title") or occupation.get("description") or ""
    else:
        occupation_text = occupation or ""

    location = (
        person.get("residence")
        or person.get("address.city")
        or person.get("country_of_residence")
        or person.get("nationality")
        or ""
    )

    try:
        snapshot = person.minibio()
    except Exception:
        snapshot = ""

    return {
        "name": str(person.get("name") or getattr(person, "name", "Participant")),
        "age": str(person.get("age") or ""),
        "occupation": str(occupation_text),
        "location": str(location),
        "snapshot": str(snapshot),
    }


def _extract_spoken_text(actions: Any) -> str:
    if not actions:
        return ""

    spoken: list[str] = []
    for item in actions:
        if not isinstance(item, dict):
            continue
        action = item.get("action") or {}
        if not isinstance(action, dict):
            continue
        if str(action.get("type", "")).upper() == "TALK":
            content = str(action.get("content") or "").strip()
            if content:
                spoken.append(content)

    return "\n".join(spoken).strip()


def _recent_person_history(transcript: list[dict], person_name: str, limit: int = 2) -> str:
    lines: list[str] = []
    for turn in reversed(transcript[-6:]):
        for response in turn.get("responses", []):
            if response.get("name") == person_name and response.get("response"):
                lines.append(
                    f"Earlier, you said in response to '{turn.get('question', '')}': "
                    f"{response['response']}"
                )
                if len(lines) >= limit:
                    return "\n".join(reversed(lines))
    return "\n".join(reversed(lines))


def ask_room(
    people: list[Any],
    spec: RoomSpec,
    question: str,
    transcript: list[dict] | None = None,
) -> list[dict[str, str]]:
    """Ask one moderated question to the room."""

    transcript = transcript or []
    round_number = len(transcript)
    ordered_people = list(people)
    if round_number % 2 == 1:
        ordered_people.reverse()

    responses: list[dict[str, str]] = []
    comments_this_round: list[str] = []

    for person in ordered_people:
        card = persona_card(person)
        personal_history = _recent_person_history(transcript, card["name"])
        peer_context = "\n".join(comments_this_round[-3:]) or "(No one else has spoken yet.)"

        prompt = f"""
        You are participating in a small moderated customer discussion. Stay in
        character as the person you have been defined to be. You are not an AI
        assistant, consultant, marketer or researcher.

        STIMULUS SHOWN TO THE ROOM:
        {spec.idea}

        MODERATOR'S QUESTION:
        {question}

        COMMENTS ALREADY MADE IN THIS ROUND:
        {peer_context}

        YOUR OWN RELEVANT EARLIER COMMENTS:
        {personal_history or '(None yet.)'}

        Respond naturally from your own circumstances, habits, constraints and
        preferences. It is completely acceptable to dislike the idea, not care,
        be confused, reject the price, contradict another participant or remain
        uncertain. Do not become helpful merely because the moderator asked.

        If another participant's comment genuinely changes or sharpens your
        response, react to it. Otherwise give your independent view. Avoid
        summarising the group. Speak in first person and keep the spoken response
        under roughly 140 words. Then stop.
        """

        try:
            actions = person.listen_and_act(
                prompt,
                return_actions=True,
                communication_display=False,
            )
            response_text = _extract_spoken_text(actions)
        except Exception as exc:
            response_text = f"[Participant could not respond: {exc}]"

        if not response_text:
            response_text = "[No spoken response returned.]"

        responses.append({"name": card["name"], "response": response_text})
        comments_this_round.append(f"{card['name']}: {response_text}")

    order = {persona_card(person)["name"]: idx for idx, person in enumerate(people)}
    responses.sort(key=lambda response: order.get(response["name"], 999))
    return responses
