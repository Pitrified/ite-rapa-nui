"""Drive the static page in headless Chromium: cards, the way back and settings.

The page in ``web/`` is served from a local port for the module,
and each test opens it in a fresh browser page.
The browser is the build Playwright pins, from the shared cache
(``uv run playwright install chromium`` fetches it when it is missing).
"""

from collections.abc import Iterator
from functools import partial
from http.server import SimpleHTTPRequestHandler
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import threading

from playwright.sync_api import Browser
from playwright.sync_api import Locator
from playwright.sync_api import Page
from playwright.sync_api import Playwright
from playwright.sync_api import expect
from playwright.sync_api import sync_playwright
import pytest

WEB_FOL = Path(__file__).resolve().parents[2] / "web"
SETTINGS_KEY = "ite-rapa-nui:settings:v1"
PROGRESS_KEY = "ite-rapa-nui:progress:v1"
LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]
NO_TOPIC = ""  # the value of the "No topic" checkbox and its entry in the stored list
EMPTY_MESSAGE = "No cards match your filters."


class QuietHandler(SimpleHTTPRequestHandler):
    """Serve files without logging each request to stderr."""

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        """Drop the request log line."""


@pytest.fixture(scope="module")
def base_url() -> Iterator[str]:
    """Serve ``web/`` on a free local port for the module."""
    handler = partial(QuietHandler, directory=str(WEB_FOL))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}/"
    server.shutdown()
    server.server_close()


@pytest.fixture(scope="module")
def playwright() -> Iterator[Playwright]:
    """Start Playwright for the module."""
    with sync_playwright() as pw:
        yield pw


@pytest.fixture(scope="module")
def browser(playwright: Playwright) -> Iterator[Browser]:
    """Launch headless Chromium for the module."""
    chromium = playwright.chromium.launch()
    yield chromium
    chromium.close()


@pytest.fixture
def page(browser: Browser, base_url: str) -> Iterator[Page]:
    """Open the page with no stored progress and wait for the first card."""
    context = browser.new_context()
    tab = context.new_page()
    tab.goto(base_url)
    expect(tab.locator("#view-cards")).to_be_visible()
    yield tab
    context.close()


def built_data() -> dict:
    """Return the built lexicon the page loads."""
    return json.loads((WEB_FOL / "data" / "lexicon.json").read_text(encoding="utf-8"))


def data_topics() -> list[str]:
    """Return the topics in the built data, sorted, then the no-topic entry."""
    topics = {topic for card in built_data()["cards"] for topic in card["topics"]}
    return [*sorted(topics), NO_TOPIC]


def level_box(page: Page, level: str) -> Locator:
    """Return the checkbox of a level in Settings."""
    return page.locator(f'input[name="level"][value="{level}"]')


def topic_box(page: Page, topic: str) -> Locator:
    """Return the checkbox of a topic in Settings (``NO_TOPIC`` for "No topic")."""
    return page.locator(f'input[name="topic"][value="{topic}"]')


GREETING = "Greeting"  # a conversation of four lines, the one the drill tests use


def open_greeting(page: Page) -> None:
    """Open the Conversation tab and pick the greeting from the picker."""
    page.locator('.tab[data-view="conversation"]').click()
    page.locator("#conv-picker button", has_text=GREETING).click()


def open_word_from_conversation(page: Page) -> None:
    """Go to the greeting, show four lines, and open the first word's card."""
    open_greeting(page)
    for _ in range(3):
        page.locator("#conv-next").click()
    page.locator("#view-conversation .words button").first.click()
    expect(page.locator("#view-cards")).to_be_visible()
    expect(page.locator("#back-row")).to_be_visible()


def open_settings(page: Page) -> None:
    """Open the Settings tab."""
    page.locator('.tab[data-view="settings"]').click()
    expect(page.locator("#view-settings")).to_be_visible()


def current_theme(page: Page) -> str | None:
    """Return the ``data-theme`` of the page, or None when it is absent."""
    return page.evaluate("document.documentElement.dataset.theme ?? null")


def lines_shown(page: Page) -> int:
    """Return how many conversation lines the page shows."""
    return page.evaluate("state.shown")


def test_page_loads_a_card(page: Page) -> None:
    """The page loads the built data and shows a Rapa Nui card."""
    expect(page.locator("#card [lang='rap']").first).to_be_visible()
    expect(page.locator("#back-row")).to_be_hidden()


def test_space_flips_the_card(page: Page) -> None:
    """Space shows the answer."""
    page.keyboard.press("Space")
    assert page.evaluate("state.flipped") is True


def test_back_link_returns_to_the_line_reached(page: Page) -> None:
    """The back link returns to the conversation, at the same line."""
    open_word_from_conversation(page)
    shown = lines_shown(page)
    page.locator("#back-to-conv").click()
    expect(page.locator("#view-conversation")).to_be_visible()
    expect(page.locator("#back-row")).to_be_hidden()
    assert lines_shown(page) == shown


def test_browser_back_returns_to_the_conversation(page: Page) -> None:
    """The browser back button returns to the conversation."""
    open_word_from_conversation(page)
    page.go_back()
    expect(page.locator("#view-conversation")).to_be_visible()


def test_escape_returns_to_the_conversation(page: Page) -> None:
    """Escape on a card opened from a word returns to the conversation."""
    open_word_from_conversation(page)
    page.keyboard.press("Escape")
    expect(page.locator("#view-conversation")).to_be_visible()


def test_conversation_tab_returns_to_the_conversation(page: Page) -> None:
    """The Conversation tab returns there and hides the back link."""
    open_word_from_conversation(page)
    page.locator('.tab[data-view="conversation"]').click()
    expect(page.locator("#view-conversation")).to_be_visible()
    expect(page.locator("#back-row")).to_be_hidden()


def test_answering_hides_the_back_link(page: Page) -> None:
    """Answering the card moves the drill on, so the back link goes away."""
    open_word_from_conversation(page)
    page.locator("#knew").click()
    expect(page.locator("#view-cards")).to_be_visible()
    expect(page.locator("#back-row")).to_be_hidden()


def test_footer_shows_version_and_local(page: Page) -> None:
    """Without build.json the footer shows the built version and ``local``."""
    version = page.evaluate("state.data.app_version")
    expect(page.locator("#version")).to_have_text(f"v{version} · local")


def test_footer_shows_the_deployed_commit(browser: Browser, base_url: str) -> None:
    """With the build.json a deploy writes, the footer shows the short commit."""
    context = browser.new_context()
    tab = context.new_page()
    tab.route(
        "**/build.json",
        lambda route: route.fulfill(
            json={"commit": "0123456789abcdef", "deployed": "2026-12-14T00:00:00Z"}
        ),
    )
    tab.goto(base_url)
    expect(tab.locator("#version")).to_contain_text("· 0123456")
    expect(tab.locator("#version")).to_have_attribute(
        "title", "Deployed 2026-12-14T00:00:00Z"
    )
    context.close()


def test_theme_switch_sets_data_theme_and_survives_reload(page: Page) -> None:
    """Choosing Dark sets ``data-theme`` on the page, and a reload keeps it."""
    open_settings(page)
    page.locator('input[name="theme"][value="dark"]').check()
    assert current_theme(page) == "dark"
    page.locator('input[name="theme"][value="light"]').check()
    assert current_theme(page) == "light"
    page.locator('input[name="theme"][value="dark"]').check()
    page.reload()
    assert current_theme(page) == "dark"
    open_settings(page)
    expect(page.locator('input[name="theme"][value="dark"]')).to_be_checked()


def test_stored_theme_applies_before_the_page_script(page: Page) -> None:
    """The inline head script sets the theme, even when ``app.js`` never runs."""
    open_settings(page)
    page.locator('input[name="theme"][value="dark"]').check()
    page.route("**/app.js", lambda route: route.abort())
    page.reload()
    assert current_theme(page) == "dark"


def test_system_theme_leaves_no_data_theme(page: Page) -> None:
    """System removes ``data-theme`` so the system colors decide, after a reload too."""
    assert current_theme(page) is None
    open_settings(page)
    page.locator('input[name="theme"][value="light"]').check()
    assert current_theme(page) == "light"
    page.locator('input[name="theme"][value="system"]').check()
    assert current_theme(page) is None
    page.reload()
    assert current_theme(page) is None


def test_turning_off_english_hides_english_glosses(page: Page) -> None:
    """With English off, a flipped card shows the Spanish gloss only."""
    page.locator("#card").click()
    expect(page.locator('#card p[lang="en"]').first).to_be_visible()
    open_settings(page)
    page.locator('input[name="lang"][value="en"]').uncheck()
    page.locator('.tab[data-view="cards"]').click()
    expect(page.locator('#card p[lang="en"]')).to_have_count(0)
    expect(page.locator('#card p[lang="es"]').first).to_be_visible()


def test_turning_off_english_hides_it_in_the_gloss_prompt(page: Page) -> None:
    """In the gloss-to-Rapa Nui direction, the prompt uses the shown languages."""
    open_settings(page)
    page.locator('input[name="lang"][value="en"]').uncheck()
    page.locator('input[name="direction"][value="gloss-to-rap"]').check()
    page.locator('.tab[data-view="cards"]').click()
    expect(page.locator('#card .prompt[lang="en"]')).to_have_count(0)
    expect(page.locator('#card .prompt[lang="es"]')).to_have_count(1)


def test_last_language_cannot_be_turned_off(page: Page) -> None:
    """The one language left on stays checked and disabled."""
    open_settings(page)
    english = page.locator('input[name="lang"][value="en"]')
    spanish = page.locator('input[name="lang"][value="es"]')
    english.uncheck()
    expect(spanish).to_be_checked()
    expect(spanish).to_be_disabled()
    english.check()
    expect(spanish).to_be_enabled()
    assert page.evaluate("state.settings.languages") == ["en", "es"]


def test_direction_survives_reload(page: Page) -> None:
    """The Settings direction writes the setting, and a reload keeps it."""
    open_settings(page)
    page.locator('input[name="direction"][value="gloss-to-rap"]').check()
    assert page.evaluate("state.settings.direction") == "gloss-to-rap"
    page.reload()
    assert page.evaluate("state.settings.direction") == "gloss-to-rap"
    expect(page.locator('#card .prompt[lang="en"]')).to_have_count(1)
    open_settings(page)
    expect(
        page.locator('input[name="direction"][value="gloss-to-rap"]')
    ).to_be_checked()


def test_tapping_the_card_shows_and_hides_the_answer(page: Page) -> None:
    """The card is the flip control: a tap shows the answer, a second tap hides it."""
    card = page.locator("#card")
    expect(page.locator("#flip")).to_have_count(0)
    expect(card).to_have_attribute("aria-expanded", "false")
    expect(card.locator(".tap-hint")).to_be_visible()
    card.click()
    assert page.evaluate("state.flipped") is True
    expect(card).to_have_attribute("aria-expanded", "true")
    expect(card.locator(".answer")).to_be_visible()
    card.click()
    assert page.evaluate("state.flipped") is False
    card.focus()
    page.keyboard.press("Enter")
    assert page.evaluate("state.flipped") is True


def test_answer_buttons_and_bottom_tabs(page: Page) -> None:
    """Buttons read "Show again", "Knew it"; Sources and Settings go below."""
    expect(page.locator("#again")).to_have_text("Show again")
    expect(page.locator("#knew")).to_have_text("Knew it")
    expect(page.locator("#direction")).to_have_count(0)
    expect(page.locator("header .tab")).to_have_count(2)
    card_box = page.locator("#card").bounding_box()
    sources_box = page.locator('.tab[data-view="about"]').bounding_box()
    assert card_box is not None
    assert sources_box is not None
    assert sources_box["y"] > card_box["y"] + card_box["height"]
    page.locator('.tab[data-view="about"]').click()
    expect(page.locator("#view-about")).to_be_visible()
    expect(page.locator('.tab[data-view="settings"]')).to_be_visible()


def test_reset_clears_progress(page: Page) -> None:
    """Reset my progress in Settings forgets the answered cards."""
    page.locator("#knew").click()
    stored = page.evaluate(f"JSON.parse(localStorage.getItem('{PROGRESS_KEY}'))")
    assert len(stored) == 1
    expect(page.locator("#reset")).to_be_hidden()
    open_settings(page)
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("#reset").click()
    stored = page.evaluate(
        f"JSON.parse(localStorage.getItem('{PROGRESS_KEY}') ?? '{{}}')"
    )
    assert stored == {}
    assert page.evaluate("state.progress") == {}


def test_reset_declined_keeps_progress(page: Page) -> None:
    """Dismissing the confirmation keeps the progress."""
    page.locator("#knew").click()
    open_settings(page)
    page.once("dialog", lambda dialog: dialog.dismiss())
    page.locator("#reset").click()
    assert len(page.evaluate("state.progress")) == 1


@pytest.mark.parametrize(
    ("stored", "theme", "direction", "languages"),
    [
        ("{not json", "system", "rap-to-gloss", ["en", "es"]),
        ("null", "system", "rap-to-gloss", ["en", "es"]),
        (
            '{"theme": "neon", "direction": 3, "languages": ["xx"]}',
            "system",
            "rap-to-gloss",
            ["en", "es"],
        ),
        (
            '{"theme": "dark", "languages": []}',
            "dark",
            "rap-to-gloss",
            ["en", "es"],
        ),
        (
            '{"theme":"light","direction":"gloss-to-rap","languages":["es","xx"]}',
            "light",
            "gloss-to-rap",
            ["es"],
        ),
    ],
)
def test_bad_stored_settings_fall_back_per_field(
    page: Page,
    stored: str,
    theme: str,
    direction: str,
    languages: list[str],
) -> None:
    """A corrupt or old stored value falls back to the default of each bad field."""
    page.evaluate(f"localStorage.setItem('{SETTINGS_KEY}', {stored!r})")
    page.reload()
    expect(page.locator("#view-cards")).to_be_visible()
    assert page.evaluate("state.settings") == {
        "theme": theme,
        "direction": direction,
        "languages": languages,
        "excludedLevels": [],
        "excludedTopics": [],
    }
    assert current_theme(page) == (None if theme == "system" else theme)


def test_theme_colors_follow_system_unless_chosen(
    browser: Browser, base_url: str
) -> None:
    """In a dark system, System is dark and Light overrides it; the reverse for Dark."""
    context = browser.new_context(color_scheme="dark")
    tab = context.new_page()
    tab.goto(base_url)
    expect(tab.locator("#view-cards")).to_be_visible()
    read_bg = "getComputedStyle(document.body).backgroundColor"
    assert tab.evaluate(read_bg) == "rgb(20, 24, 27)"
    open_settings(tab)
    tab.locator('input[name="theme"][value="light"]').check()
    assert tab.evaluate(read_bg) == "rgb(251, 250, 247)"
    tab.locator('input[name="theme"][value="system"]').check()
    assert tab.evaluate(read_bg) == "rgb(20, 24, 27)"
    context.close()
    context = browser.new_context(color_scheme="light")
    tab = context.new_page()
    tab.goto(base_url)
    assert tab.evaluate(read_bg) == "rgb(251, 250, 247)"
    open_settings(tab)
    tab.locator('input[name="theme"][value="dark"]').check()
    assert tab.evaluate(read_bg) == "rgb(20, 24, 27)"
    context.close()


def test_settings_list_every_level_and_topic_with_counts(page: Page) -> None:
    """All six levels and every topic of the data are listed, with their card counts."""
    cards = built_data()["cards"]
    open_settings(page)
    for level in LEVELS:
        count = sum(card["cefr_level"] == level for card in cards)
        expect(level_box(page, level)).to_be_checked()
        expect(
            page.locator("#level-options label").nth(LEVELS.index(level))
        ).to_have_text(f"{level} ({count})")
    topics = data_topics()
    expect(page.locator('input[name="topic"]')).to_have_count(len(topics))
    for index, topic in enumerate(topics):
        if topic == NO_TOPIC:
            label, count = "No topic", sum(not card["topics"] for card in cards)
        else:
            label, count = topic, sum(topic in card["topics"] for card in cards)
        expect(topic_box(page, topic)).to_be_checked()
        expect(page.locator("#topic-options label").nth(index)).to_have_text(
            f"{label} ({count})"
        )
    expect(page.locator("#match-count")).to_have_text(
        f"{len(cards)} of {len(cards)} cards match"
    )


def test_unchecking_a1_keeps_only_other_levels(page: Page) -> None:
    """With A1 off, the count drops by the A1 cards and no A1 card is drilled."""
    cards = built_data()["cards"]
    others = {card["id"] for card in cards if card["cefr_level"] != "A1"}
    assert others, "the data needs a card above A1 for this test"
    open_settings(page)
    level_box(page, "A1").uncheck()
    expect(page.locator("#match-count")).to_have_text(
        f"{len(others)} of {len(cards)} cards match"
    )
    page.locator('.tab[data-view="cards"]').click()
    for _ in range(8):
        assert page.evaluate("state.currentId") in others
        page.locator("#knew").click()


def test_no_level_selected_shows_the_empty_message(page: Page) -> None:
    """With every level off the card area says so, and its button opens Settings."""
    open_settings(page)
    for level in LEVELS:
        level_box(page, level).uncheck()
    expect(page.locator("#match-count")).to_contain_text("0 of ")
    page.locator('.tab[data-view="cards"]').click()
    expect(page.locator("#card")).to_contain_text(EMPTY_MESSAGE)
    assert page.evaluate("state.currentId") is None
    expect(page.locator("#card")).not_to_have_attribute("role", "button")
    for button in ("#again", "#knew"):
        expect(page.locator(button)).to_be_disabled()
    page.keyboard.press("Space")
    page.keyboard.press("ArrowRight")
    assert page.evaluate("state.flipped") is False
    assert page.evaluate("state.progress") == {}
    page.locator("#open-settings").click()
    expect(page.locator("#view-settings")).to_be_visible()
    level_box(page, "A1").check()
    page.locator('.tab[data-view="cards"]').click()
    expect(page.locator("#card")).not_to_contain_text(EMPTY_MESSAGE)
    expect(page.locator("#knew")).to_be_enabled()
    assert page.evaluate("state.cardsById.get(state.currentId).cefr_level") == "A1"


def test_topic_filter_narrows_the_count_and_the_drill(page: Page) -> None:
    """With "numbers" and "No topic" off, only cards of other topics are drilled."""
    cards = built_data()["cards"]
    expected = [
        card for card in cards if card["topics"] and set(card["topics"]) - {"numbers"}
    ]
    open_settings(page)
    topic_box(page, "numbers").uncheck()
    topic_box(page, NO_TOPIC).uncheck()
    expect(page.locator("#match-count")).to_have_text(
        f"{len(expected)} of {len(cards)} cards match"
    )
    page.locator('.tab[data-view="cards"]').click()
    allowed = {card["id"] for card in expected}
    for _ in range(12):
        assert page.evaluate("state.currentId") in allowed
        page.locator("#knew").click()


def test_filters_survive_reload(page: Page) -> None:
    """The unchecked level and topics stay unchecked after a reload."""
    open_settings(page)
    level_box(page, "A2").uncheck()
    topic_box(page, "animals").uncheck()
    topic_box(page, NO_TOPIC).uncheck()
    stored = page.evaluate(f"JSON.parse(localStorage.getItem('{SETTINGS_KEY}'))")
    assert stored["excludedLevels"] == ["A2"]
    assert stored["excludedTopics"] == ["animals", NO_TOPIC]
    page.reload()
    assert page.evaluate("state.settings.excludedLevels") == ["A2"]
    assert page.evaluate("state.settings.excludedTopics") == ["animals", NO_TOPIC]
    open_settings(page)
    expect(level_box(page, "A2")).not_to_be_checked()
    expect(level_box(page, "A1")).to_be_checked()
    expect(topic_box(page, "animals")).not_to_be_checked()
    expect(topic_box(page, NO_TOPIC)).not_to_be_checked()
    expect(topic_box(page, "food")).to_be_checked()


@pytest.mark.parametrize(
    ("stored", "excluded_levels", "excluded_topics"),
    [
        (
            '{"excludedLevels":["A2","Z9",3],"excludedTopics":["food","gone",""]}',
            ["A2"],
            ["food", ""],
        ),
        ('{"excludedLevels": ["C2", "A1"], "excludedTopics": []}', ["A1", "C2"], []),
        ('{"excludedLevels": "A1", "excludedTopics": null}', [], []),
        # the first filter fields, which list what was on, are ignored
        ('{"levels": ["A1"], "topics": ["food"]}', [], []),
    ],
)
def test_stored_unknown_filters_are_dropped(
    page: Page,
    stored: str,
    excluded_levels: list[str],
    excluded_topics: list[str],
) -> None:
    """An unknown stored level or topic is dropped; a bad list means nothing is off."""
    page.evaluate(f"localStorage.setItem('{SETTINGS_KEY}', {stored!r})")
    page.reload()
    expect(page.locator("#view-cards")).to_be_visible()
    assert page.evaluate("state.settings.excludedLevels") == excluded_levels
    assert page.evaluate("state.settings.excludedTopics") == excluded_topics


def test_topic_missing_from_the_stored_exclusions_stays_on(page: Page) -> None:
    """A topic the stored list does not mention is on, as a later topic would be."""
    cards = built_data()["cards"]
    stored = json.dumps({"excludedTopics": ["animals"]})
    page.evaluate(
        "([key, value]) => localStorage.setItem(key, value)", [SETTINGS_KEY, stored]
    )
    page.reload()
    open_settings(page)
    expect(topic_box(page, "animals")).not_to_be_checked()
    for topic in data_topics():
        if topic != "animals":
            expect(topic_box(page, topic)).to_be_checked()
    matching = [
        card
        for card in cards
        if not card["topics"] or set(card["topics"]) - {"animals"}
    ]
    expect(page.locator("#match-count")).to_have_text(
        f"{len(matching)} of {len(cards)} cards match"
    )


def test_conversation_word_opens_its_card_under_a_filter_that_excludes_it(
    page: Page,
) -> None:
    """The user asked for that card, so filters do not hide it; answering it does."""
    open_settings(page)
    for level in LEVELS:
        level_box(page, level).uncheck()
    open_word_from_conversation(page)
    expect(page.locator("#card")).not_to_contain_text(EMPTY_MESSAGE)
    expect(page.locator("#card [lang='rap']").first).to_be_visible()
    page.locator("#knew").click()
    expect(page.locator("#card")).to_contain_text(EMPTY_MESSAGE)
    expect(page.locator("#back-row")).to_be_hidden()


def test_card_shows_level_and_topics_on_the_answer(page: Page) -> None:
    """The level and topics appear with the answer, not on the prompt."""
    expect(page.locator("#card .tags")).to_have_count(0)
    page.locator("#card").click()
    expected = page.evaluate(
        "[state.cardsById.get(state.currentId).cefr_level,"
        " ...state.cardsById.get(state.currentId).topics].join(' · ')"
    )
    expect(page.locator("#card .tags")).to_have_text(expected)


def test_conversation_shows_its_level_next_to_the_title(page: Page) -> None:
    """The conversation title carries the level of the conversation."""
    conv = next(c for c in built_data()["conversations"] if c["title"] == GREETING)
    open_greeting(page)
    expect(page.locator("#conv-picker button[aria-pressed='true']")).to_have_text(
        f"{conv['title']} · {conv['cefr_level']}"
    )
