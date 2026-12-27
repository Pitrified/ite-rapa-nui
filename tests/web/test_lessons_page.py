"""Drive the lesson page in ``web/`` in headless Chromium: the path, a run, settings.

The server and browser fixtures are in ``conftest.py``;
each test opens the page in a fresh browser context, so nothing is stored.
The tests answer through the attributes the page sets for them:
``data-right`` on the right choice, ``data-pair`` on the two tiles of a pair
and ``data-order`` on an order tile, its place in the sentence.
"""

from collections.abc import Iterator
import json
from pathlib import Path
import re

from playwright.sync_api import Browser
from playwright.sync_api import ConsoleMessage
from playwright.sync_api import Page
from playwright.sync_api import expect
import pytest

WEB_FOL = Path(__file__).resolve().parents[2] / "web"
PROGRESS_KEY = "ite-rapa-nui:lessons:v1"
SETTINGS_KEY = "ite-rapa-nui:lessons-settings:v1"
FIRST_LESSON = "l__iorana"
FIRST_REVIEW = "l__review_1"
EXERCISE_TYPES = {"meaning", "rapanui", "reply", "order", "match"}
MAX_STEPS = 200  # a run never needs this many taps; stops a broken page looping


def built_data() -> dict:
    """Return the built lexicon the page loads."""
    return json.loads((WEB_FOL / "data" / "lexicon.json").read_text(encoding="utf-8"))


def lessons_in_order() -> list[dict]:
    """Return the lessons and reviews of the data in path order."""
    return sorted(built_data()["lessons"], key=lambda lesson: lesson["number"])


def lesson_by_id(lesson_id: str) -> dict:
    """Return one lesson of the data."""
    return next(row for row in built_data()["lessons"] if row["id"] == lesson_id)


def open_page(
    browser: Browser, base_url: str, route: str = "#/", locale: str = "en-US"
) -> Page:
    """Open the page at a hash route in a new context and wait for it to draw."""
    context = browser.new_context(viewport={"width": 390, "height": 844}, locale=locale)
    tab = context.new_page()
    tab.goto(f"{base_url}{route}")
    expect(tab.locator("#status")).to_be_hidden()
    return tab


@pytest.fixture
def page(browser: Browser, base_url: str) -> Iterator[Page]:
    """Open the path in English with nothing stored."""
    tab = open_page(browser, base_url, locale="en-US")
    expect(tab.locator("#path li").first).to_be_visible()
    yield tab
    tab.context.close()


def stage_phase(page: Page) -> str | None:
    """Return the part of the run on screen: meet, practice, exchange or end."""
    return page.locator("#lesson-stage").get_attribute("data-phase")


def exercise_type(page: Page) -> str | None:
    """Return the exercise type of the question on screen."""
    return page.locator("#lesson-stage").get_attribute("data-exercise")


def question_total(page: Page) -> int:
    """Return the number of questions in the queue, from "Question n of N"."""
    match = re.search(r"(\d+)\D+(\d+)", page.locator("#lesson-step").inner_text())
    assert match is not None
    return int(match.group(2))


def question_signature(page: Page) -> str:
    """Return what tells one question from another: its type, prompt and answer."""
    stage = page.locator("#lesson-stage")
    parts = [exercise_type(page) or ""]
    for selector in [".prompt", ".translation", "[data-right='true']"]:
        found = stage.locator(selector)
        if found.count() > 0:
            parts.append(found.first.inner_text())
    if exercise_type(page) == "match":
        parts.extend(sorted(stage.locator(".tile").all_inner_texts()))
    return " | ".join(parts)


def answer_right(page: Page) -> None:
    """Answer the question on screen with the right answer."""
    stage = page.locator("#lesson-stage")
    kind = exercise_type(page)
    if kind in {"meaning", "rapanui", "reply"}:
        stage.locator("[data-right='true']").click()
    elif kind == "order":
        for i in range(stage.locator(".tile").count()):
            stage.locator(f".tile[data-order='{i}']").click()
        stage.locator(".check").click()
    elif kind == "match":
        for i in range(stage.locator(".tile[data-side='rap']").count()):
            stage.locator(f".tile[data-side='rap'][data-pair='{i}']").click()
            stage.locator(f".tile[data-side='meaning'][data-pair='{i}']").click()
    else:
        pytest.fail(f"unknown exercise type {kind!r}")


def answer_wrong(page: Page) -> None:
    """Answer the question on screen wrong."""
    stage = page.locator("#lesson-stage")
    kind = exercise_type(page)
    if kind in {"meaning", "rapanui", "reply"}:
        stage.locator(".choice:not([data-right])").first.click()
    elif kind == "order":
        for i in reversed(range(stage.locator(".tile").count())):
            stage.locator(f".tile[data-order='{i}']").click()
        stage.locator(".check").click()
    elif kind == "match":
        stage.locator(".tile[data-side='rap'][data-pair='0']").click()
        stage.locator(".tile[data-side='meaning'][data-pair='1']").click()
        answer_right(page)
    else:
        pytest.fail(f"unknown exercise type {kind!r}")


def run_to_end(page: Page) -> list[str]:
    """Tap through the run on screen answering right; return the types answered."""
    answered = []
    for _ in range(MAX_STEPS):
        phase = stage_phase(page)
        if phase == "end":
            return answered
        if phase == "practice":
            answered.append(exercise_type(page) or "")
            answer_right(page)
            expect(page.locator("#lesson-feedback")).to_have_class(
                re.compile("is-right")
            )
        page.locator("#lesson-next").click()
    pytest.fail("the run did not reach its end")


def skip_meet(page: Page) -> None:
    """Tap Next through the meet part, up to the first question."""
    for _ in range(MAX_STEPS):
        if stage_phase(page) == "practice":
            return
        page.locator("#lesson-next").click()
    pytest.fail("no question after the meet part")


def pick_language(page: Page, code: str) -> None:
    """Choose a language in the header picker."""
    page.locator("#language-picker").select_option(code)


def end_score_numbers(page: Page) -> tuple[int, int]:
    """Return (right, total) from the end screen, whatever the language."""
    match = re.search(r"(\d+)\D+(\d+)", page.locator("#end-score").inner_text())
    assert match is not None
    return int(match.group(1)), int(match.group(2))


def open_settings(page: Page) -> None:
    """Open Settings from the header."""
    page.locator(".nav a[data-view='settings']").click()
    expect(page.locator("#view-settings")).to_be_visible()


def expected_labels() -> list[str]:
    """Return the path labels: lessons counted on their own, reviews as "Review"."""
    labels = []
    count = 0
    for lesson in lessons_in_order():
        if lesson["kind"] == "review":
            labels.append("Review")
        else:
            count += 1
            labels.append(f"Lesson {count}")
    return labels


def test_path_lists_every_lesson_in_order(page: Page) -> None:
    """The path shows the 13 lessons and reviews in order, with their labels."""
    entries = page.locator("#path .path-entry")
    expect(entries).to_have_count(13)
    order = [lesson["id"] for lesson in lessons_in_order()]
    assert [e.get_attribute("data-lesson") for e in entries.all()] == order
    labels = page.locator("#path .path-label").all_inner_texts()
    assert labels == expected_labels()
    first = lessons_in_order()[0]
    expect(entries.first).to_contain_text(first["emoji"])
    expect(entries.first).to_contain_text(first["title"]["en"])
    expect(entries.nth(4)).to_contain_text("Lessons 1 to 4")


def test_first_lesson_is_next_and_nothing_is_locked(page: Page) -> None:
    """With no progress, lesson 1 is "Next"; a later lesson opens all the same."""
    expect(page.locator("#path .is-next")).to_have_count(1)
    expect(page.locator(f"[data-lesson='{FIRST_LESSON}'] .is-next")).to_be_visible()
    page.locator("[data-lesson='l__people']").click()
    expect(page.locator("#view-lesson")).to_be_visible()
    expect(page.locator("#lesson-title")).to_have_text("People")


def test_lesson_1_asks_the_planned_questions(page: Page) -> None:
    """Lesson 1 asks two per card, one or two per sentence, one per reply line."""
    data = built_data()
    cards = {card["id"] for card in data["cards"]}
    sentences = {row["id"]: row for row in data["sentences"]}
    lesson = lesson_by_id(FIRST_LESSON)
    card_count = sum(item in cards for item in lesson["items"])
    in_sentences = [sentences[item] for item in lesson["items"] if item in sentences]
    per_sentence = sum(1 + (len(s["text"].split()) >= 2) for s in in_sentences)
    exchange = next(c for c in data["conversations"] if c["id"] == lesson["exchange"])
    match = 1 if card_count >= 4 else 0
    expected = 2 * card_count + per_sentence + match + len(exchange["turns"]) - 1
    page.goto(f"{page.url.split('#')[0]}#/lesson/{FIRST_LESSON}")
    skip_meet(page)
    assert question_total(page) == expected


def test_full_run_of_lesson_1_marks_it_done(page: Page) -> None:
    """All right answers give the full score; the lesson is done after a reload."""
    page.locator(f"[data-lesson='{FIRST_LESSON}']").click()
    expect(page.locator("#lesson-stage")).to_have_attribute("data-phase", "meet")
    run_to_end(page)
    score = page.locator("#end-score").inner_text()
    match = re.search(r"(\d+) of (\d+)", score)
    assert match is not None
    assert match.group(1) == match.group(2)
    stored = page.evaluate(f"JSON.parse(localStorage.getItem('{PROGRESS_KEY}'))")
    total = int(match.group(2))
    assert stored == {FIRST_LESSON: {"done": True, "best": total, "total": total}}
    page.locator("#end-next").click()
    expect(page.locator("#lesson-label")).to_have_text("Lesson 2")
    page.goto(f"{page.url.split('#')[0]}#/")
    page.reload()
    expect(page.locator(f"[data-lesson='{FIRST_LESSON}'] .is-done")).to_be_visible()
    expect(page.locator("[data-lesson='l__thanks_and_yes'] .is-next")).to_be_visible()


def test_wrong_answer_brings_the_question_back_at_the_end(page: Page) -> None:
    """A wrong answer shows the right one; the question comes back last, once."""
    page.locator(f"[data-lesson='{FIRST_LESSON}']").click()
    skip_meet(page)
    total = question_total(page)
    first = question_signature(page)
    answer_wrong(page)
    expect(page.locator("#lesson-feedback")).to_have_class(re.compile("is-wrong"))
    shown_right = page.locator("#lesson-stage :is(.is-right, .correction)")
    expect(shown_right.first).to_be_visible()
    assert question_total(page) == total + 1
    last = first
    for _ in range(MAX_STEPS):
        page.locator("#lesson-next").click()
        if stage_phase(page) != "practice":
            break
        last = question_signature(page)
        answer_right(page)
    assert last == first
    run_to_end(page)
    expect(page.locator("#end-score")).to_contain_text(f"{total - 1} of {total}")


def test_every_exercise_type_accepts_its_right_answer(page: Page) -> None:
    """Lesson 3 asks all five types; each takes the right answer."""
    page.locator("[data-lesson='l__one_two_three']").click()
    answered = run_to_end(page)
    assert set(answered) == EXERCISE_TYPES


def test_review_has_no_meet_and_asks_sixteen(page: Page) -> None:
    """A review starts with a question, asks 16 and ends with the score."""
    page.locator(f"[data-lesson='{FIRST_REVIEW}']").click()
    expect(page.locator("#lesson-stage")).to_have_attribute("data-phase", "practice")
    assert question_total(page) == 16
    answered = run_to_end(page)
    assert len(answered) == 16
    expect(page.locator("#end-score")).to_contain_text("16 of 16")


def test_hash_route_opens_a_lesson_and_back_returns(
    browser: Browser, base_url: str
) -> None:
    """``#/lesson/<id>`` opens that lesson; the browser back button leaves it."""
    tab = open_page(browser, base_url, "#/lesson/l__people")
    expect(tab.locator("#view-lesson")).to_be_visible()
    expect(tab.locator("#lesson-title")).to_have_text("People")
    tab.locator(".nav a[data-view='about']").click()
    expect(tab.locator("#view-about")).to_be_visible()
    tab.go_back()
    expect(tab.locator("#view-lesson")).to_be_visible()
    tab.context.close()


def test_unknown_lesson_route_shows_the_path(browser: Browser, base_url: str) -> None:
    """A route to a lesson the data does not have falls back to the path."""
    tab = open_page(browser, base_url, "#/lesson/l__nope")
    expect(tab.locator("#view-path")).to_be_visible()
    tab.context.close()


def test_spanish_changes_the_interface_and_meanings(page: Page) -> None:
    """Español in the picker swaps strings and meanings, and survives a reload."""
    pick_language(page, "es")
    expect(page.locator(".nav a[data-view='path']")).to_have_text("Lecciones")
    assert page.evaluate("document.documentElement.lang") == "es"
    expect(page.locator("#path .path-label").first).to_have_text("Lección 1")
    page.reload()
    expect(page.locator("#language-picker")).to_have_value("es")
    open_settings(page)
    expect(page.locator("#settings-title")).to_have_text("Ajustes")
    page.locator(".nav a[data-view='path']").click()
    expect(page.locator("#path .path-label").first).to_have_text("Lección 1")
    expect(page.locator("#path .path-title").nth(1)).to_have_text("Gracias y sí")
    page.locator(f"[data-lesson='{FIRST_LESSON}']").click()
    expect(page.locator("#lesson-stage .meaning")).to_have_text("hola")
    # the respelling is for English readers only
    expect(page.locator("#lesson-stage .respelling")).to_have_count(0)
    expect(page.locator("#lesson-stage .badge").first).to_have_text("IA")


@pytest.mark.parametrize(
    "route",
    ["#/", "#/lesson/l__people", "#/settings", "#/about"],
    ids=["path", "lesson", "settings", "about"],
)
def test_language_picker_is_in_the_header_on_every_view(
    browser: Browser, base_url: str, route: str
) -> None:
    """The picker shows in the header on the path, a lesson, Settings and About."""
    tab = open_page(browser, base_url, route)
    expect(tab.locator(".site-header #language-picker")).to_be_visible()
    expect(tab.locator("#language-picker")).to_have_accessible_name("Language")
    tab.context.close()


def test_language_picker_options_come_from_the_list(page: Page) -> None:
    """Two options in list order, each as flag and own name with its lang."""
    options = page.locator("#language-picker option")
    assert options.all_inner_texts() == ["🇬🇧 English", "🇪🇸 Español"]
    assert [o.get_attribute("value") for o in options.all()] == ["en", "es"]
    assert [o.get_attribute("lang") for o in options.all()] == ["en", "es"]
    expect(page.locator("#language-picker")).to_have_value("en")
    pick_language(page, "es")
    expect(page.locator("#language-picker")).to_have_accessible_name("Idioma")
    assert page.locator("#language-picker option").all_inner_texts() == [
        "🇬🇧 English",
        "🇪🇸 Español",
    ]


def test_language_hint_is_in_about_not_settings(page: Page) -> None:
    """The settings view has no language control; About says the meanings follow it."""
    open_settings(page)
    expect(page.locator("#view-settings input[name='language']")).to_have_count(0)
    page.locator(".nav a[data-view='about']").click()
    expect(page.locator("#view-about")).to_contain_text(
        "The meanings are shown in this language too."
    )


def test_language_change_mid_meet_keeps_the_step(page: Page) -> None:
    """At meet step 2 the picker redraws that card in Spanish; the lesson goes on."""
    data = built_data()
    lesson = lesson_by_id(FIRST_LESSON)
    card = next(c for c in data["cards"] if c["id"] == lesson["items"][1])
    page.locator(f"[data-lesson='{FIRST_LESSON}']").click()
    page.locator("#lesson-next").click()
    expect(page.locator("#lesson-step")).to_have_text(re.compile(r"^New 2 of "))
    expect(page.locator("#lesson-stage .meaning")).to_have_text(
        card["glosses"]["en"]["lead"]
    )
    pick_language(page, "es")
    expect(page.locator("#lesson-step")).to_have_text(re.compile(r"^Nuevo 2 de "))
    expect(page.locator("#lesson-stage .meaning")).to_have_text(
        card["glosses"]["es"]["lead"]
    )
    expect(page.locator("#lesson-title")).to_have_text(lesson["title"]["es"])
    expect(page.locator("#lesson-next")).to_have_text("Siguiente")
    assert stage_phase(page) == "meet"
    run_to_end(page)
    right, total = end_score_numbers(page)
    assert right == total


@pytest.mark.parametrize("first_try", ["right", "wrong"])
def test_language_change_on_an_answered_question_keeps_the_feedback(
    page: Page, first_try: str
) -> None:
    """An answered question stays answered after the switch, and counts once."""
    page.locator(f"[data-lesson='{FIRST_LESSON}']").click()
    skip_meet(page)
    total = question_total(page)
    if first_try == "right":
        answer_right(page)
        expected_class = "is-right"
    else:
        answer_wrong(page)
        expected_class = "is-wrong"
        total += 1
    feedback = page.locator("#lesson-feedback")
    expect(feedback).to_have_class(re.compile(expected_class))
    english_feedback = feedback.inner_text()
    pick_language(page, "es")
    expect(page.locator("#lesson-step")).to_have_text(f"Pregunta 1 de {total}")
    expect(feedback).to_have_class(re.compile(expected_class))
    assert feedback.inner_text() != english_feedback
    expect(page.locator("#lesson-next")).to_have_text("Continuar")
    expect(page.locator("#lesson-stage button:enabled")).to_have_count(0)
    page.locator("#lesson-next").click()
    run_to_end(page)
    right, end_total = end_score_numbers(page)
    assert end_total == total - (first_try == "wrong")
    assert right == end_total - (first_try == "wrong")
    stored = page.evaluate(f"JSON.parse(localStorage.getItem('{PROGRESS_KEY}'))")
    assert stored == {FIRST_LESSON: {"done": True, "best": right, "total": end_total}}


def test_language_change_on_the_end_screen_records_once(page: Page) -> None:
    """Switching on the end screen redraws the score and records once."""
    page.evaluate(
        f"""() => {{
            window.writes = 0;
            const setItem = Storage.prototype.setItem;
            Storage.prototype.setItem = function (key, value) {{
                if (key === '{PROGRESS_KEY}') window.writes += 1;
                return setItem.call(this, key, value);
            }};
        }}"""
    )
    page.locator(f"[data-lesson='{FIRST_LESSON}']").click()
    run_to_end(page)
    assert page.evaluate("window.writes") == 1
    pick_language(page, "es")
    expect(page.locator("#end-score")).to_contain_text("Acertaste")
    assert stage_phase(page) == "end"
    assert page.evaluate("window.writes") == 1


def test_english_meet_shows_the_respelling_with_its_mark(page: Page) -> None:
    """In English the meet card shows the respelling and its AI mark."""
    page.locator(f"[data-lesson='{FIRST_LESSON}']").click()
    respelling = page.locator("#lesson-stage .respelling")
    expect(respelling).to_contain_text("RAH")
    expect(respelling.locator(".badge")).to_have_text("AI")
    expect(page.locator("#lesson-stage .meaning")).to_have_text("hello")


def test_language_defaults_to_the_browser(browser: Browser, base_url: str) -> None:
    """A browser set to Spanish opens the page in Spanish."""
    tab = open_page(browser, base_url, locale="es-CL")
    expect(tab.locator(".nav a[data-view='path']")).to_have_text("Lecciones")
    tab.context.close()


def test_no_console_error_in_a_lesson_and_a_review(
    browser: Browser, base_url: str
) -> None:
    """Lesson 1 and review 1 run with no console error, in both languages.

    The 404 of ``build.json``, which only a deploy writes, is expected locally.
    """
    for language in ["en", "es"]:
        context = browser.new_context(viewport={"width": 390, "height": 844})
        context.add_init_script(
            f"localStorage.setItem('{SETTINGS_KEY}', "
            f"JSON.stringify({{language: '{language}', theme: 'system'}}))"
        )
        tab = context.new_page()
        errors: list[str] = []

        def on_console(message: ConsoleMessage, errors: list[str] = errors) -> None:
            if message.type in {"error", "warning"} and not message.location.get(
                "url", ""
            ).endswith("build.json"):
                errors.append(message.text)

        tab.on("console", on_console)
        tab.on("pageerror", lambda error, errors=errors: errors.append(str(error)))
        for lesson_id in [FIRST_LESSON, FIRST_REVIEW]:
            tab.goto(f"{base_url}#/lesson/{lesson_id}")
            expect(tab.locator("#view-lesson")).to_be_visible()
            run_to_end(tab)
        assert errors == []
        context.close()


def test_theme_survives_reload_and_applies_before_the_script(page: Page) -> None:
    """Dark sets ``data-theme``; the head script sets it even without main.js."""
    open_settings(page)
    page.locator("input[name='theme'][value='dark']").check()
    assert page.evaluate("document.documentElement.dataset.theme") == "dark"
    page.route("**/js/main.js", lambda route: route.abort())
    page.reload()
    assert page.evaluate("document.documentElement.dataset.theme") == "dark"


def test_reset_clears_progress(page: Page) -> None:
    """Reset my progress, confirmed, forgets the lessons done."""
    page.evaluate(
        f"localStorage.setItem('{PROGRESS_KEY}', JSON.stringify("
        f"{{{FIRST_LESSON}: {{done: true, best: 3, total: 4}}}}))"
    )
    open_settings(page)
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("#reset").click()
    expect(page.locator("#reset-status")).not_to_be_empty()
    assert page.evaluate(f"localStorage.getItem('{PROGRESS_KEY}')") == "{}"


@pytest.mark.parametrize(
    "stored",
    [
        "{not json",
        "[1, 2]",
        '{"l__iorana": {"done": "yes", "best": 1, "total": 2}}',
    ],
)
def test_broken_stored_progress_is_dropped(page: Page, stored: str) -> None:
    """A stored progress that cannot be read leaves every lesson not done."""
    page.evaluate(f"localStorage.setItem('{PROGRESS_KEY}', {stored!r})")
    page.reload()
    expect(page.locator("#path .path-entry")).to_have_count(13)
    expect(page.locator("#path .is-done")).to_have_count(0)


def test_footer_shows_version_and_local(page: Page) -> None:
    """Without build.json the footer shows the built version and ``local``."""
    version = built_data()["app_version"]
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
    context.close()


def test_about_lists_the_sources(page: Page) -> None:
    """About lists each source of the data with its license."""
    page.locator(".nav a[data-view='about']").click()
    sources = built_data()["sources"]
    expect(page.locator("#about-sources li")).to_have_count(len(sources))
    expect(page.locator("#about-sources")).to_contain_text(sources[0]["license"])


def test_both_pages_link_the_icon(page: Page, base_url: str) -> None:
    """The lesson page and the drill link web/icon.svg, and it is served as SVG."""
    for path in ["", "words/"]:
        page.goto(base_url + path)
        href = page.evaluate("document.querySelector('link[rel=icon]').href")
        assert href == base_url + "icon.svg"
        response = page.request.get(href)
        assert response.status == 200
        assert response.headers["content-type"] == "image/svg+xml"
