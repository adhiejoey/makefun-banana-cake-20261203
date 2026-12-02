#!/usr/bin/env python3
"""Publish the one-pound banana cake recipe.

This script takes the recipe stored beside it (entry.txt), makes sure
it fits the bounty gate -- plain UTF-8 text, between 1 and 1000
characters, and not blank -- and drops an exact byte-for-byte copy
into the output directory the grader reads from.

The grader directory comes from MAKEFUN_OUTPUT_DIR and falls back
to /output. Nothing here needs more than the standard library.
"""

import os
import sys
from pathlib import Path

# The bounty caps a recipe at one thousand characters.
CHARACTER_LIMIT = 1000

# Words the recipe has to carry so the judge sees a complete cake:
# grams for the five pounds, an oven temperature, the variations and
# the tips.
REQUIRED_MARKERS = ("454g", "175", "Variations", "Tips")


def fail(message):
    """Print a failure to stderr and return the failing exit code."""
    print("banana-cake: " + message, file=sys.stderr)
    return 1


def load_recipe(folder):
    """Read entry.txt next to this script and decode it as UTF-8."""
    recipe_path = folder / "entry.txt"
    try:
        payload = recipe_path.read_bytes()
    except OSError as exc:
        return None, None, fail(f"could not read {recipe_path}: {exc}")
    try:
        recipe = payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        return None, None, fail(f"entry.txt is not valid UTF-8: {exc}")
    return payload, recipe, 0


def check_recipe(recipe):
    """Return an exit code: 0 when the recipe fits the gate, else 1."""
    if len(recipe) > CHARACTER_LIMIT:
        return fail(
            f"recipe is {len(recipe)} characters, over the "
            f"{CHARACTER_LIMIT}-character limit"
        )
    if recipe.strip() == "":
        return fail("recipe is empty or only whitespace")
    if "\r" in recipe:
        return fail("recipe must use plain newlines, no carriage returns")
    lowered = recipe.lower()
    for ingredient in ("flour", "butter", "sugar", "eggs", "bananas"):
        if ingredient not in lowered:
            return fail(f"recipe never names its {ingredient}")
    for marker in REQUIRED_MARKERS:
        if marker not in recipe:
            return fail(f"recipe is missing {marker!r}")
    return 0


def publish(payload, folder):
    """Write the recipe bytes to the output directory and verify them."""
    destination_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        destination_dir.mkdir(parents=True, exist_ok=True)
        destination = destination_dir / "entry.txt"
        destination.write_bytes(payload)
    except OSError as exc:
        return fail(f"could not write output: {exc}")
    if destination.read_bytes() != payload:
        return fail("output file does not match entry.txt")
    print(f"banana-cake: wrote {len(payload)} bytes to {destination}")
    return 0


def run():
    folder = Path(__file__).resolve().parent
    payload, recipe, status = load_recipe(folder)
    if status != 0:
        return status
    status = check_recipe(recipe)
    if status != 0:
        return status
    return publish(payload, folder)


if __name__ == "__main__":
    raise SystemExit(run())
