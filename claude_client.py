# claude_client.py
# Job of this file: read your goals + pantry, ask Claude for 3 meal options,
# and return them as a Python list of dictionaries.

import json
import os
from anthropic import Anthropic

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def read_file(path):
    # Open a text file and return everything in it as one string
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def build_prompt(goals, pantry, craving, meal):
    # This is the instruction we send to Claude.
    # We tell it EXACTLY what shape of JSON to return so our code can read it.
    prompt = f"""You are my personal meal planner. 

MY GOALS (my own targets and preferences):
{goals}

WHAT I HAVE AT HOME:
{pantry}

WHAT I'M IN THE MOOD FOR TODAY:
{craving}

MEAL I'M MAKING: {meal}

Give me 3 different options for this ONE meal ({meal}). Use the targets for that meal in my goals.

Rules:
- Only use ingredients from my pantry list. You may also assume salt, pepper, water and cooking oil.
- Every meal must fit the per-meal targets in my goals.
- Give every ingredient's weight in grams, since I use a food scale.
- Macros are estimates. Base them on the gram weights you give.
- Make the 3 options actually different from each other.

Return ONLY valid JSON, with no other text, in exactly this shape:
{{
  "options": [
    {{
      "name": "string",
      "why": "one sentence on why it fits my craving and goals",
      "time_minutes": 0,
      "macros": {{"calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0}},
      "ingredients": [{{"item": "string", "grams": 0}}],
      "steps": ["string"]
    }}
  ]
}}"""
    return prompt


def get_meal_options(craving, meal):
    # Step 1: read your two data files
    goals = read_file("data/goals.md")
    pantry = read_file("data/pantry.md")

    # Step 2: build the instruction
    prompt = build_prompt(goals, pantry, craving, meal)

    # Step 3: send it to Claude
    response = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=8000,
        messages=[{"role": "user", "content": prompt}],
    )

    # Step 4: Claude's answer is text. Pull out the text part.
    text = ""
    for block in response.content:
        if block.type == "text":
            text = block.text

    # Step 5: turn the JSON text into a Python dictionary
    # (if Claude ever adds extra text, this line will throw an error - that's
    # a good thing to handle later on Day 3)
    # print("STOP REASON:", response.stop_reason)
    # print("RAW TEXT:", repr(text[:300]))
    data = json.loads(text)

    # Step 6: return just the list of 3 options
    return data["options"]
