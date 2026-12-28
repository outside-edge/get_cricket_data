"""Parse downloaded cricket scorecards."""

import csv
import os
import re

INPUT_FOLDER = [
    "espncricinfo-t20",
    "espncricinfo-lista",
    "espncricinfo-fc",
    "espncricinfo-odi",
    "espncricinfo-t20i",
    "espncricinfo-test",
]
FINAL_OUTPUT_FILE = "final_output.csv"

HEADER = (
    "url, team1, team2, win_toss, bat_or_bowl, outcome, win_game, "
    "date, day_n_night, ground, rain, duckworth_lewis, match_id, type_of_match"
)


def findWithPattern(mystr, startPattern, endPattern):
    _, found, tail = mystr.partition(startPattern)
    if not found:
        return "", mystr
    value, found, rest = tail.partition(endPattern)
    return (value, rest) if found else ("", tail)


def extractDataFrom(data):
    team1, tmp = findWithPattern(data, 'class="teamLink">', "</a>")
    team2, tmp = findWithPattern(tmp, 'class="teamLink">', "</a>")

    toss_div, tmp = findWithPattern(
        data,
        "Toss  - <span class='normal'>",
        "</span>",
    )
    teams = [team for team in (team1, team2) if team]
    win_toss = ""
    label = toss_div.strip()
    for team in sorted(teams, key=len, reverse=True):
        if label == team or label.startswith(
            (team + ",", team + " who ", team + " and ", team + " won ")
        ):
            win_toss = team
            break

    decision = re.findall(r"\w+", label.removeprefix(win_toss))
    if "bat" in decision:
        bat_or_bowl = "bat"
    elif "field" in decision:
        bat_or_bowl = "bowl"
    else:
        bat_or_bowl = ""

    outcome, tmp = findWithPattern(
        data,
        '<div class="innings-requirement">',
        "</div>",
    )
    win_game = ""
    # A drawn match may name a first-innings winner. A tied match can
    # name a bowl-out or eliminator winner in parentheses.
    before, won, _ = outcome.partition(" won ")
    if won and "drawn" not in outcome:
        for team in teams:
            if before.strip() == team or before.rstrip().endswith("(" + team):
                win_game = team
                break

    titleDiv, tmp = findWithPattern(data, "<title>", "</title>")
    date = "".join(titleDiv.split("|")[0].split(",")[-2:])

    day_n_night = int(data.find("day/night") > -1)

    ground, tmp = findWithPattern(
        data,
        'title="view the ground profile for',
        '"',
    )

    matchNotesDiv, tmp = findWithPattern(data, ">Match Notes<", "</div>")
    rain = int(" rain" in matchNotesDiv or "Rain" in matchNotesDiv)

    duckworth_lewis = int(data.find("D/L method") > -1)

    match_id, tmp = findWithPattern(data, 'data-matchId="', '"')

    return (
        team1,
        team2,
        win_toss,
        bat_or_bowl,
        outcome,
        win_game,
        date,
        day_n_night,
        ground,
        rain,
        duckworth_lewis,
        match_id,
    )


def main():
    # Missing input folders must not truncate a previous export.
    pending = FINAL_OUTPUT_FILE + ".tmp"
    with open(pending, "w", encoding="utf-8", newline="") as output:
        output.write(HEADER + "\n")
        rows = csv.writer(output, quoting=csv.QUOTE_ALL, lineterminator="\n")
        for folder in INPUT_FOLDER:
            print("Processing", folder)
            match_type = folder.split("-")[-1].upper()
            for filename in os.listdir(folder):
                url = os.path.join(folder, filename)
                if not os.path.isfile(url) or not filename.endswith(".html"):
                    continue
                with open(url, encoding="utf-8") as page:
                    fields = extractDataFrom(page.read())
                rows.writerow((url, *fields, match_type))
    os.replace(pending, FINAL_OUTPUT_FILE)


if __name__ == "__main__":
    main()
