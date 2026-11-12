from shapemind.agent.models import AgentRun
from shapemind.present.texts import Texts
from shapemind.present.turn import answer


def run_with(**fields) -> AgentRun:
    return AgentRun(question="Frage", model="test", **fields)


def test_wrong_language_gets_the_note():
    run = run_with(answer="The side is 6.24.", status="answered", language_ok=False)
    assert answer(run, Texts("de")) == (
        "The side is 6.24.\n\n_Diese Antwort ist möglicherweise nicht auf Deutsch._"
    )


def test_right_language_is_shown_as_it_is():
    run = run_with(answer="Die Seite ist 6,24.", status="answered")
    assert answer(run, Texts("de")) == "Die Seite ist 6,24."


def test_model_error_hides_the_technical_detail():
    run = run_with(
        answer="Could not get a reply from the model: HTTP 500", status="error"
    )
    assert answer(run, Texts("fr")) == "Aucune réponse du modèle."
