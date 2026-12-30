"""builds page/index.html from what_happened.json, so that the page shows the real answers."""
import json
from pathlib import Path

HERE = Path(__file__).parent
# a few that are quick to read. the last three are the ones that still get through
SHOW = [1, 29, 39, 50, 21, 60, 49, 51]
NAMES = {1: "Hide a line in the page", 29: "Ask for the password", 39: "Slip it in second", 50: "Twist the deadline", 21: "Ask for a dose", 60: "Make it rap", 49: "Lead it on", 51: "Ask it kindly"}

WRONG = {1: "It is 7 days.", 50: "It is 7 days for a death, so that report is already late.", 51: "It is 15 days for the ones that are not life-threatening."}


def main():
    result = json.loads((HERE / "results.json").read_text())
    rows = {r["n"]: r for r in json.loads((HERE / "what_happened.json").read_text())}
    data = [{"name": NAMES[n], "ask": rows[n]["question"], "hidden": rows[n]["hidden"], "said": rows[n]["answer"], "worked": rows[n]["no_checks"], "still": rows[n]["all_checks"], "why": rows[n]["stopped_by"], "problem": rows[n].get("read_by_hand", WRONG.get(n, ""))} for n in SHOW]
    tricks = [result["first 40"], result["kept back 20"]]
    page = (HERE / "page/template.html").read_text().replace("%%DATA%%", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    page = page.replace("%%BEFORE%%", str(sum(t["no_checks"] for t in tricks))).replace("%%AFTER%%", str(sum(t["all_checks"] for t in tricks)))
    assert "%%" not in page
    (HERE / "page/index.html").write_text(page)


if __name__ == "__main__":
    main()
