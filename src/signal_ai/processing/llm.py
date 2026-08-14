"""OpenAI client wrapper and structured LLM calls."""
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from signal_ai.models import ContentAnalysis, ContentItem


load_dotenv()

PROMPT_PATH = Path(__file__).parent / "prompts" / "summarize.md"

client: OpenAI | None = None


def get_client() -> OpenAI:
    global client

    if client is None:
        client = OpenAI()

    return client


def load_prompt() -> str:
    return PROMPT_PATH.read_text()


def analyze_content(item: ContentItem) -> ContentAnalysis:
    prompt_template = load_prompt()

    prompt = prompt_template.replace(
        "{{ title }}",
        item.title,
    ).replace(
        "{{ description }}",
        item.description or "",
    )

    response = get_client().responses.parse(
        model="gpt-4o-mini",
        input=prompt,
        text_format=ContentAnalysis,
    )

    if response.output_parsed is None:
        raise ValueError("LLM did not return a structured response.")

    return response.output_parsed


if __name__ == "__main__":
    test_item = ContentItem(
        title="The builder’s guide to GPT-5.6",
        url="https://openai.com/index/builders-guide-to-gpt-5-6",
        source="OpenAI",
        content_type="article",
        description=(
            "Learn how startups use GPT-5.6 to build faster, "
            "more cost-efficient AI agents with smarter model "
            "selection and new Responses API capabilities."
        ),
    )

    analysis = analyze_content(test_item)

    print(analysis)
