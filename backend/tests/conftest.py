import pytest
from pydantic_ai.messages import ModelResponse, TextPart
from pydantic_ai.models.function import FunctionModel

from shapemind.agent.router import router


@pytest.fixture(autouse=True)
def fake_router():
    reply = ModelResponse(parts=[TextPart('{"groups": []}')])
    with router.override(model=FunctionModel(lambda messages, info: reply)):
        yield
