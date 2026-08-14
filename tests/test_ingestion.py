"""Tests for ingestion behavior."""

from signal_ai.ingestion.cleaning import clean_text
from signal_ai.ingestion.rss import parse_blog_feed_data


def test_clean_text_strips_html_and_normalizes_whitespace() -> None:
    assert clean_text("<p>Hello&nbsp; <strong>world</strong></p>") == "Hello world"


def test_parse_blog_feed_data_normalizes_posts() -> None:
    feed_data = """
    <rss version="2.0">
      <channel>
        <title>Example AI Blog</title>
        <item>
          <guid>post-1</guid>
          <title>New GenAI Launch</title>
          <link>https://example.com/posts/genai-launch</link>
          <description><![CDATA[<p>A useful launch summary.</p>]]></description>
          <pubDate>Fri, 14 Aug 2026 10:00:00 GMT</pubDate>
          <author>editor@example.com</author>
          <category>GenAI</category>
        </item>
      </channel>
    </rss>
    """

    posts = parse_blog_feed_data("https://example.com/feed.xml", feed_data)

    assert len(posts) == 1
    assert posts[0].source_name == "Example AI Blog"
    assert posts[0].title == "New GenAI Launch"
    assert posts[0].url == "https://example.com/posts/genai-launch"
    assert posts[0].summary == "A useful launch summary."
    assert posts[0].tags == ["GenAI"]
