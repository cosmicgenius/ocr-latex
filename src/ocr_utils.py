import os
from google import genai
from PIL import Image
from typing import List
from prompts import HEADER_PROMPT, TRANSCRIPTION_PROMPT

def _parse(raw_response: str) -> str:
    lines = raw_response.split("\n")
    start_line = None
    end_line = None
    for i, line in enumerate(lines):
        if line.startswith("```"):
            start_line = i
            break
    for i, line in reversed(list(enumerate(lines))):
        if line.startswith("```"):
            end_line = i
            break
    return "\n".join(lines[start_line + 1:end_line])


def generate_latex_header(
    client: genai.Client,
    model: str,
    images: List[Image.Image]
) -> str:
    """
    Generates a LaTeX header (documentclass, packages, macros) based on a sample of pages.
    """
    chat = client.chats.create(model=model)

    # Batch images into groups of 3
    batch_size = 3
    image_batches = [images[i:i + batch_size] for i in range(0, len(images), batch_size)]

    if len(image_batches) == 1:
        response = chat.send_message([HEADER_PROMPT] + image_batches[0])
        print(f"Single batch response: {response.text}")
        return _parse(response.text)
    
    # First message: System prompt + first batch
    first_batch = image_batches[0]
    initial_prompt = (
        f"{HEADER_PROMPT}\n\n"
        f"I will provide {len(images)} images in total, in batches of {batch_size} "
        f"({len(image_batches)} batches). "
        "You are encouraged to jot down any notes or any progress toward creating the LaTeX header as you go. "
        "Here is the first batch."
    )
    response = chat.send_message([initial_prompt] + first_batch)
    print(f"Batch 1 response: {response.text}")
    
    # Middle batches
    for i, batch in enumerate(image_batches[1:-1], start=1):
        response = chat.send_message([f"Here is batch {i+1} / {len(image_batches)} of images."] + batch)
        print(f"Batch {i+1} response: {response.text}")

    # Last batch
    last_batch = image_batches[-1]
    response = chat.send_message([f"Here is batch {len(image_batches)} / {len(image_batches)} of images. This is the final batch. Please generate the LaTeX header now."] + last_batch)
    print(f"Final response: {response.text}")
    return _parse(response.text)

def transcribe_page(
    client: genai.Client,
    model: str,
    image: Image.Image,
    header: str
) -> str:
    """
    Transcribes a single page image to LaTeX content, using the provided header as context.
    """
    
    prompt = TRANSCRIPTION_PROMPT.format(header=header)
    content = [prompt, image]
    
    response = client.models.generate_content(
        model=model,
        contents=content
    )
    return _parse(response.text)
