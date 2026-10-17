from shapemind.tools.geometry import circumcircle, triangle_from_sas

# What the LLM sees: name, description and parameters (JSON Schema).
# It never sees the Python code.

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "triangle_from_sas",
            "description": "Build a triangle from two sides a, b and the angle C between them. Returns sides, angles, area and the triangle id.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "First side length"},
                    "angle_c_deg": {
                        "type": "number",
                        "description": "Angle between a and b, in degrees",
                    },
                    "b": {"type": "number", "description": "Second side length"},
                },
                "required": ["a", "angle_c_deg", "b"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "circumcircle",
            "description": "The circle through all three corners of a triangle built earlier. "
            "Returns radius R and centre.",
            "parameters": {
                "type": "object",
                "properties": {
                    "triangle_id": {
                        "type": "string",
                        "description": "Id of a triangle, e.g. T1",
                    },
                },
                "required": ["triangle_id"],
            },
        },
    },
]

# Maps the name the LLM asks for to the real Python function.
FUNCTIONS = {"triangle_from_sas": triangle_from_sas, "circumcircle": circumcircle}
