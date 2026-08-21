from __future__ import annotations

import hmac
import json
import os

import streamlit as st

from roomful.engine import RoomfulEngineError, ask_room, build_room, persona_card
from roomful.models import RoomSpec


st.set_page_config(page_title="Roomful", page_icon="🪑", layout="wide")

STARTERS = {
    "First reaction": "You have just encountered this for the first time. What is your immediate reaction? What is appealing, unappealing, unclear or irrelevant to you?",
    "What stops you?": "What would most likely stop you from trying or buying this, even if parts of it sound useful?",
    "Pricing": "Think about your own budget and alternatives. How would you react to the price or pricing model described here, and what would make it feel cheap, fair or too expensive?",
    "Future direction": "If this product existed and you used it, what is the one change or addition that would make it materially more useful to you?",
    "Custom": "",
}


def require_access() -> bool:
    expected = os.getenv("ROOMFUL_ACCESS_CODE", "").strip()
    if not expected:
        return True
    if st.session_state.get("roomful_access") is True:
        return True

    st.title("Roomful")
    st.caption("Private beta")
    entered = st.text_input("Access code", type="password")
    if st.button("Enter", type="primary"):
        if hmac.compare_digest(entered.strip(), expected):
            st.session_state.roomful_access = True
            st.rerun()
        else:
            st.error("That code doesn't match.")
    return False


def reset_room() -> None:
    for key in ("room_spec", "room_people", "room_transcript"):
        st.session_state.pop(key, None)


def export_payload() -> str:
    spec: RoomSpec = st.session_state.room_spec
    people = st.session_state.room_people
    payload = {
        "room": spec.to_dict(),
        "participants": [persona_card(person) for person in people],
        "transcript": st.session_state.get("room_transcript", []),
        "note": "AI-simulated perspectives for directional exploration; not human research data.",
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


if not require_access():
    st.stop()

st.title("Roomful")
st.subheader("Put your idea in a room full of customers.")
st.caption(
    "Roomful creates AI-simulated customer perspectives from the audience you specify. "
    "It does not silently retarget your idea or pretend these are real respondents."
)

if "room_people" not in st.session_state:
    with st.form("create-room"):
        idea = st.text_area(
            "What do you want the room to react to?",
            height=160,
            placeholder="Example: A ₹1,499/month healthy meal subscription for working professionals...",
        )
        customer = st.text_input(
            "Who should be in the room?",
            placeholder="Example: Working professionals who order food online several times a week",
        )

        c1, c2, c3 = st.columns(3)
        with c1:
            city = st.text_input("City / market (optional)", placeholder="Gurgaon")
        with c2:
            age = st.text_input("Age range (optional)", placeholder="25–40")
        with c3:
            income = st.text_input("Income segment (optional)", placeholder="₹8–25 lakh/year")

        extra = st.text_area(
            "Anything else that matters for recruitment? (optional)",
            placeholder="Vegetarian + non-vegetarian; currently ordering food 3+ times/week",
        )
        room_size = st.slider("People in the room", min_value=4, max_value=8, value=6)
        create = st.form_submit_button("Create the room", type="primary", use_container_width=True)

    if create:
        if not idea.strip() or not customer.strip():
            st.error("Give me the idea and the kind of customer you want in the room.")
        elif not os.getenv("OPENAI_API_KEY") and not os.getenv("AZURE_OPENAI_KEY"):
            st.error(
                "Roomful needs an OpenAI or Azure OpenAI key because TinyTroupe uses an external model API. "
                "Set OPENAI_API_KEY (or the TinyTroupe Azure variables) in your environment."
            )
        else:
            spec = RoomSpec(
                idea=idea.strip(),
                customer=customer.strip(),
                city=city.strip(),
                age=age.strip(),
                income=income.strip(),
                extra=extra.strip(),
                room_size=room_size,
            )
            try:
                with st.spinner("Creating distinct customer perspectives..."):
                    people = build_room(spec)
                st.session_state.room_spec = spec
                st.session_state.room_people = people
                st.session_state.room_transcript = []
                st.rerun()
            except RoomfulEngineError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.exception(exc)

else:
    spec: RoomSpec = st.session_state.room_spec
    people = st.session_state.room_people
    transcript = st.session_state.setdefault("room_transcript", [])

    top_left, top_right = st.columns([4, 1])
    with top_left:
        st.markdown(f"**Audience:** {spec.customer}")
        qualifiers = " · ".join(value for value in (spec.city, spec.age, spec.income) if value)
        if qualifiers:
            st.caption(qualifiers)
    with top_right:
        if st.button("New room", use_container_width=True):
            reset_room()
            st.rerun()

    st.markdown("### Meet the room")
    cards = [persona_card(person) for person in people]
    columns = st.columns(3)
    for idx, card in enumerate(cards):
        with columns[idx % 3]:
            with st.container(border=True):
                st.markdown(f"**{card['name']}**")
                bits = [bit for bit in (card["age"], card["occupation"], card["location"]) if bit]
                if bits:
                    st.caption(" · ".join(bits))
                if card["snapshot"]:
                    st.write(card["snapshot"])

    st.divider()
    st.markdown("### Ask the room")
    starter = st.selectbox("Discussion starter", list(STARTERS.keys()), index=0)
    question = st.text_area(
        "Question / scenario",
        value=STARTERS[starter],
        height=120,
        key=f"question-{starter}",
    )

    if st.button("Ask everyone", type="primary", use_container_width=True):
        if not question.strip():
            st.error("Ask the room something first.")
        else:
            with st.spinner("The room is responding..."):
                responses = ask_room(people, spec, question.strip(), transcript)
            transcript.append({"question": question.strip(), "responses": responses})
            st.rerun()

    if transcript:
        latest = transcript[-1]
        st.markdown(f"#### {latest['question']}")
        for response in latest["responses"]:
            with st.chat_message("assistant", avatar="👤"):
                st.markdown(f"**{response['name']}**")
                st.write(response["response"])

        if len(transcript) > 1:
            with st.expander(f"Earlier discussion ({len(transcript) - 1} rounds)"):
                for turn in transcript[:-1]:
                    st.markdown(f"**Q: {turn['question']}**")
                    for response in turn["responses"]:
                        st.markdown(f"**{response['name']}:** {response['response']}")
                    st.divider()

        st.download_button(
            "Download room transcript",
            data=export_payload(),
            file_name="roomful-session.json",
            mime="application/json",
            use_container_width=True,
        )

st.divider()
with st.expander("What this is — and isn't"):
    st.markdown(
        """
        Roomful is a fast qualitative simulation. The people are generated by an LLM-backed persona engine and are **not human research participants**.

        Use the output to discover questions, objections, scenarios and hypotheses worth testing. Do not treat percentages or consensus from a small simulated room as population statistics.
        """
    )
