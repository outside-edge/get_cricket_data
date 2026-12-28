## Get Cricket Data

Scripts for scraping [espncricinfo.com](http://www.espncricinfo.com/) and data from 42,683 distinct match page IDs.

### Scripts

* [scraper.py](scripts/scraper.py) is the historical Python 2 downloader. Only the first-class query is active.
* [parser.py](scripts/parser.py) runs under Python 3.9+ and expects six local scorecard directories listed in `INPUT_FOLDER`. These directories are absent from the repository. Run the regression tests from the repository root with `python3 -m unittest discover -s scripts`.

### Data

[final_output.csv](data/final_output.csv) has 43,185 rows, one per page and format. For pooled counts, use the numeric filename in `url` as the page ID (for example, `404314` in `espncricinfo-t20/404314.html`). The `match_id` column is blank on 442 rows. Count each page once and retain both format labels separately for the 502 pages that occur twice. The other fields agree across those pairs.

The original parser could mistake Bangladesh A for Bangladesh. We corrected 19 `win_game` values using the team named in `outcome`. The original toss text is unavailable. On 72 rows, `win_toss` names the first team and that name is part of the second team's name. Treat those tosses as uncertain. We left them unchanged.

### Application
* Article based on the historical data: [Fairly Random](https://github.com/outside-edge/toss_up)
* An article based on previous version of the data: [Cricket: An Unfairly Random Game?](http://gbytes.gsood.com/2011/05/07/cricket-an-unfairly-random-game/)

### License

The license is only for the scripts and not for the data. The scripts are released under the [MIT License](https://opensource.org/licenses/MIT)
