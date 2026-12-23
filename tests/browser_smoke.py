"""Optional Chrome smoke test. Launch run_app.py first. Uses offline mode only."""
import argparse
from pathlib import Path
import requests
from playwright.sync_api import sync_playwright,expect

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"reports/final/screenshots"
NAMES = dict(home="01_home",onboarding="02_user_onboarding",discover="03_movie_discovery",
    recommendations="04_recommendations",chat="05_ai_chatbot",filters="06_dynamic_preferences",
    feedback="07_feedback",why="08_explanations",favorites="09_favorites",analytics="10_analytics",about="12_about")


def run(page,url):
    page.goto(url)
    page.set_default_timeout(18000)
    def visible(label):
        page.get_by_text(label,exact=True).first.wait_for()
    def click(label):
        page.get_by_text(label,exact=True).first.click()
        page.wait_for_timeout(900)
    def snap(name):
        page.wait_for_timeout(800)
        assert not page.locator('[data-testid="stException"]').count()
        assert page.locator(".scene").evaluate_all("els=>els.every(e=>e.complete && e.naturalWidth>0)")
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
        page.mouse.move(3,3)
        page.screenshot(path=OUTPUT/(NAMES.get(name,name)+".png"))
        print("Captured",name,flush=True)

    visible("Get Recommendations")
    snap("home")
    click("My Recommendations")
    field = page.get_by_label("Find favorites",exact=True)
    field.fill("Toy Story")
    field.press("Enter")
    page.wait_for_timeout(1000)
    for title in ["Toy Story (1995)","Toy Story 2 (1999)","Toy Story 3 (2010)"]:
        page.get_by_role("combobox",name="Favorite movies").first.click()
        click(title)
        page.keyboard.press("Escape")
    page.get_by_role("combobox",name="Prefer genres").first.click()
    page.get_by_role("option",name="Adventure",exact=True).first.click()
    page.keyboard.press("Escape")
    snap("onboarding")
    click("Build my list")
    visible("10 picks · Content-based")
    click("My Favorites")
    expect(page.get_by_text("Undo like",exact=True)).to_have_count(3)
    snap("favorites")
    click("Undo like")
    expect(page.get_by_text("Undo like",exact=True)).to_have_count(2)
    click("Reset session")
    visible("Get Recommendations")
    page.get_by_role("combobox").first.click()
    click("Demo viewer 1")
    visible("Get Recommendations")
    click("Get Recommendations")
    visible("10 picks · Popularity")
    snap("recommendations")
    for label in ["Why?","Like","Dislike","Skip","Seen"]:
        click(label)
        if label in ["Why?","Seen"]:
            snap("why" if label=="Why?" else "feedback")
        text = page.locator("body").inner_text()
        assert ("training." in text if label=="Why?" else "Recorded "+label.lower() in text),label
    click("My Favorites")
    visible("Undo like")
    page.get_by_role("combobox").first.click()
    click("Anonymous")
    visible("Get Recommendations")
    click("My Favorites")
    visible("No titles in this list yet.")
    click("AI Movie Assistant")
    snap("assistant")
    for text in ["I liked Shutter Island.","Only films from 2000 onward.","Skip horror.","I have seen the first one."]:
        entry = page.locator("textarea").last
        entry.fill(text)
        entry.press("Enter")
        visible(text)
        page.wait_for_timeout(750)
    visible("No Horror")
    visible("From 2000")
    page.get_by_text("No Horror",exact=True).first.evaluate("e=>e.scrollIntoView({block:'center'})")
    snap("filters")
    page.get_by_text("Why?",exact=True).first.evaluate("e=>e.scrollIntoView({block:'center'})")
    snap("chat")
    click("Remove a preference")
    click("Remove selected")
    click("Discover")
    field = page.get_by_label("Search titles",exact=True)
    field.fill("matrix")
    field.press("Enter")
    page.wait_for_timeout(900)
    snap("discover")
    click("Model Analytics")
    expect(page.locator(".js-plotly-plot")).to_have_count(9,timeout=25000)
    page.get_by_text("Final test results",exact=True).first.evaluate("e=>e.scrollIntoView({block:'center'})")
    snap("analytics")
    page.get_by_text("VALIDATION RESULTS",exact=True).first.scroll_into_view_if_needed()
    page.locator(".js-plotly-plot").nth(3).evaluate("e=>e.scrollIntoView({block:'start'})")
    snap("validation")
    click("About")
    visible("Catalog and attribution")
    snap("about")
    page.set_viewport_size({"width":390,"height":844})
    page.reload()
    visible("Get Recommendations")
    snap("mobile")
    click("Get Recommendations")
    visible("10 picks · Popularity")
    snap("mobile-list")


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url",default="http://127.0.0.1:8501")
    parser.add_argument("--api",default="http://127.0.0.1:8000")
    args = parser.parse_args()
    if requests.get(args.api+"/health",timeout=5).json()["conversation_provider"]!="rule_based":
        raise SystemExit("Start a rule_based server first")
    OUTPUT.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome",headless=True)
        page = browser.new_page(viewport={"width":1440,"height":1000})
        try:
            page.goto(args.api+"/docs")
            page.get_by_text("CineMind AI API",exact=False).first.wait_for()
            page.screenshot(path=OUTPUT/"11_swagger_api.png")
            run(page,args.url)
        except Exception:
            print(page.locator("body").inner_text()[:900])
            raise
        finally:
            browser.close()
