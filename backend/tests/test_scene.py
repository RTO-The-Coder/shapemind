import pytest
from pydantic import ValidationError

from shapemind.scene.types import CircleShape, PointShape, Scene, SegmentShape


def scene_from(*objects: dict) -> Scene:
    return Scene.model_validate(
        {"viewport": {"bbox": [-1, 1, 1, -1]}, "objects": list(objects)}
    )


def test_type_picks_the_shape_model():
    scene = scene_from(
        {"id": "C", "type": "point", "x": 0, "y": 0},
        {
            "id": "K1",
            "type": "circle",
            "center": [3.5, 0.87],
            "radius": 3.61,
            "role": "secondary",
        },
    )
    assert isinstance(scene.objects[0], PointShape)
    assert isinstance(scene.objects[1], CircleShape)


def test_from_is_from_in_the_json():
    segment = SegmentShape(id="R1", from_="O", to="B")
    assert segment.model_dump()["from"] == "O"
    assert "from_" not in segment.model_dump()


def test_defaults_are_filled_no_nulls():
    point = PointShape(id="A", x=7, y=0).model_dump()
    assert point["step"] == 1
    assert point["role"] == "primary"
    assert point["dashed"] is False
    assert point["label"] == ""


def test_unknown_type_or_role_is_rejected():
    with pytest.raises(ValidationError):
        scene_from({"id": "X", "type": "hexagon"})
    with pytest.raises(ValidationError):
        scene_from({"id": "A", "type": "point", "x": 0, "y": 0, "role": "pink"})
