"""LLM-backed vector planning for Pixel Pop Drawer's online mode."""

from __future__ import annotations

import json
import os
import re
import ssl
import urllib.error
import urllib.request
from typing import Any

import certifi

from ..common.models import OnlineDrawing, Point, VectorPrimitive

HEX_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")
DEFAULT_API_URL = "https://api.groq.com/openai/v1/chat/completions"
LEGACY_RESPONSES_URL = "https://api.groq.com/openai/v1/responses"
DEFAULT_MODEL = "openai/gpt-oss-20b"
USER_AGENT = "PixelPopDrawer/1.0"

POINT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "x": {"type": "number"},
        "y": {"type": "number"},
    },
    "required": ["x", "y"],
}

DRAWING_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "title": {"type": "string"},
        "fill": {"type": "string"},
        "accent": {"type": "string"},
        "detail": {"type": "string"},
        "outline": {
            "type": "array",
            "items": POINT_SCHEMA,
        },
        "primitives": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "kind": {
                        "type": "string",
                        "enum": ["line", "polygon", "oval", "text"],
                    },
                    "points": {
                        "type": "array",
                        "items": POINT_SCHEMA,
                    },
                    "fill": {"type": "string"},
                    "outline": {"type": "string"},
                    "width": {"type": "integer"},
                    "text": {"type": "string"},
                    "font_size": {"type": "integer"},
                },
                "required": [
                    "kind",
                    "points",
                    "fill",
                    "outline",
                    "width",
                    "text",
                    "font_size",
                ],
            },
        },
    },
    "required": ["title", "fill", "accent", "detail", "outline", "primitives"],
}


SYSTEM_PROMPT = """You design bold, recognizable sticker art as mathematical vector geometry.
Turn the user's idea into one centered drawing using normalized coordinates from -1 to 1.
Every point must be an object like {"x": -0.5, "y": 0.25}. Coordinates must be JSON
numbers, never quoted strings. For example, use {"x": 0.5, "y": -1.0}, not
{"x": "0.5", "y": "-1.0"}.
The outer outline must be a clockwise silhouette with 8-80 points. Do not repeat its first
point at the end. Interior details may use at most 24 primitives:
- line/polygon: 2-30 points
- oval: exactly 2 points, the top-left and bottom-right corners
- text: exactly 1 point and no more than 18 characters
Use "" for no fill or no outline; otherwise use six-digit hex colors. Keep all coordinates
between -1 and 1, line widths 1-8, and font sizes 10-32. Make the geometry expressive,
balanced, and easy to recognize at sticker size. Use simple shapes instead of tiny details.
The application validates every value, so satisfy all limits."""


def _points(value: Any, minimum: int, maximum: int, field: str) -> tuple[Point, ...]:
    if not isinstance(value, list) or not minimum <= len(value) <= maximum:
        raise ValueError(f"{field} needs {minimum}-{maximum} points")
    result: list[Point] = []
    for point in value:
        if isinstance(point, dict):
            x, y = point.get("x"), point.get("y")
        elif isinstance(point, list) and len(point) == 2:
            # Accept the original array representation for saved/test data.
            x, y = point
        else:
            raise ValueError(f"{field} contains an invalid point")
        if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            raise ValueError(f"{field} coordinates must be numbers")
        if not -1.1 <= float(x) <= 1.1 or not -1.1 <= float(y) <= 1.1:
            raise ValueError(f"{field} coordinates are outside the canvas")
        result.append((float(x), float(y)))
    return tuple(result)


def _color(value: Any, field: str, allow_empty: bool = False) -> str:
    if allow_empty and value == "":
        return ""
    if not isinstance(value, str) or not HEX_COLOR.fullmatch(value):
        raise ValueError(f"{field} must be a six-digit hex color")
    return value.upper()


def parse_drawing(data: Any) -> OnlineDrawing:
    """Validate untrusted model output before it reaches Tkinter."""
    if not isinstance(data, dict):
        raise ValueError("the model did not return a drawing object")

    title = str(data.get("title", "")).strip()[:28] or "AI SHAPE"
    outline = _points(data.get("outline"), 8, 80, "outline")
    raw_primitives = data.get("primitives")
    if not isinstance(raw_primitives, list) or len(raw_primitives) > 24:
        raise ValueError("primitives must be a list with at most 24 items")

    primitives: list[VectorPrimitive] = []
    point_limits = {
        "line": (2, 30),
        "polygon": (3, 30),
        "oval": (2, 2),
        "text": (1, 1),
    }
    for index, raw in enumerate(raw_primitives):
        if not isinstance(raw, dict) or raw.get("kind") not in point_limits:
            raise ValueError(f"primitive {index + 1} has an invalid kind")
        kind = raw["kind"]
        minimum, maximum = point_limits[kind]
        width = raw.get("width")
        font_size = raw.get("font_size")
        if not isinstance(width, int) or not 1 <= width <= 8:
            raise ValueError(f"primitive {index + 1} has an invalid width")
        if not isinstance(font_size, int) or not 10 <= font_size <= 32:
            raise ValueError(f"primitive {index + 1} has an invalid font size")
        text = str(raw.get("text", ""))[:18]
        primitives.append(
            VectorPrimitive(
                kind=kind,
                points=_points(
                    raw.get("points"), minimum, maximum, f"primitive {index + 1}"
                ),
                fill=_color(raw.get("fill"), "fill", allow_empty=True),
                outline=_color(raw.get("outline"), "outline", allow_empty=True),
                width=width,
                text=text,
                font_size=font_size,
            )
        )

    return OnlineDrawing(
        title=title,
        fill=_color(data.get("fill"), "fill"),
        accent=_color(data.get("accent"), "accent"),
        detail=_color(data.get("detail"), "detail"),
        outline=outline,
        primitives=tuple(primitives),
    )


def _response_text(response: dict[str, Any]) -> str:
    choices = response.get("choices")
    if isinstance(choices, list) and choices:
        message = choices[0].get("message", {})
        content = message.get("content")
        if isinstance(content, str) and content:
            return content
        refusal = message.get("refusal")
        if refusal:
            raise RuntimeError(str(refusal))

    # Retain compatibility with a Responses-shaped payload from a custom endpoint.
    for output in response.get("output", []):
        if output.get("type") != "message":
            continue
        for content in output.get("content", []):
            if content.get("type") == "output_text" and isinstance(
                content.get("text"), str
            ):
                return content["text"]
            if content.get("type") == "refusal":
                raise RuntimeError(
                    content.get("refusal") or "The model refused this request."
                )
    error = response.get("error")
    if isinstance(error, dict) and error.get("message"):
        raise RuntimeError(str(error["message"]))
    raise RuntimeError("The model returned no drawing.")


def _api_url() -> str:
    configured = os.environ.get("PIXEL_POP_GROQ_API_URL", DEFAULT_API_URL).rstrip("/")
    if configured == LEGACY_RESPONSES_URL:
        return DEFAULT_API_URL
    return configured


def generate_drawing(prompt: str, timeout: float = 45.0) -> OnlineDrawing:
    """Ask Groq's Chat Completions API for a validated vector drawing."""
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Set GROQ_API_KEY before using online mode.")

    payload = {
        "model": os.environ.get("PIXEL_POP_GROQ_MODEL", DEFAULT_MODEL),
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "pixel_pop_vector_drawing",
                "strict": True,
                "schema": DRAWING_SCHEMA,
            },
        },
        "max_completion_tokens": 6000,
    }
    request = urllib.request.Request(
        _api_url(),
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    try:
        tls_context = ssl.create_default_context(cafile=certifi.where())
        with urllib.request.urlopen(
            request, timeout=timeout, context=tls_context
        ) as result:
            response = json.loads(result.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            body = json.loads(exc.read().decode("utf-8"))
            error = body.get("error")
            if isinstance(error, dict):
                message = error.get("message")
            elif isinstance(error, str):
                message = error
            else:
                message = body.get("detail") or body.get("message") or body.get("title")
        except (json.JSONDecodeError, AttributeError):
            message = None
        if message:
            raise RuntimeError(f"{message} (HTTP {exc.code})") from exc
        raise RuntimeError(f"Online request failed ({exc.code}).") from exc
    except urllib.error.URLError as exc:
        if "CERTIFICATE_VERIFY_FAILED" in str(exc.reason):
            raise RuntimeError(
                "TLS certificate verification failed. Reinstall the app dependencies."
            ) from exc
        raise RuntimeError(f"Could not reach the model: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError("The online service returned invalid JSON.") from exc

    try:
        return parse_drawing(json.loads(_response_text(response)))
    except json.JSONDecodeError as exc:
        raise RuntimeError("The model returned an invalid drawing.") from exc
