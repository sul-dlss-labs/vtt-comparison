#!/usr/bin/env python

import csv
import pathlib
import re

import vttdiff
from bs4 import BeautifulSoup as soup

DATA = pathlib.Path("data")
SOURCE_VTTS = DATA / "Argo Stage Corrected VTT files"
THREEPLAY_VTTS = DATA / "3-Play webVTT"
ECHOLABS_VTTS =  DATA / "echo_labs-vtt"
OUTPUT = pathlib.Path("docs")

def main():
    with open("docs/index.csv", "w") as output:
        csv_output = csv.DictWriter(output, fieldnames=[
            "reference",
            "target",
            "wer",
            "mer",
            "wil",
            "wip",
            "hits",
            "substitutions",
            "insertions",
            "deletions",
            "diff"
        ])

        csv_output.writeheader()

        for ref_vtt in reference_vtt_files():

            threeplay_vtt = threeplay(ref_vtt)
            if not threeplay_vtt.is_file():
                raise Exception(f"unable to find 3play vtt for {ref_vtt}")

            analyze(csv_output, ref_vtt, threeplay_vtt)

            echolabs_vtt = echolabs(ref_vtt)
            if not echolabs_vtt.is_file():
                raise Exception(f"unable to find echolabs vtt for {ref_vtt}")

            analyze(csv_output, ref_vtt, echolabs_vtt)

    write_html()


def reference_vtt_files():
    for path in SOURCE_VTTS.iterdir():
        if path.suffix == ".vtt":
            yield path


def threeplay(ref_vtt):
    name = ref_vtt.name

    # strip the collection druid from the start
    name = re.sub(r'^.+?_', '', name)

    # remove portion
    name = name.replace("mp4.en", "")

    return THREEPLAY_VTTS / name


def echolabs(ref_vtt):
    name = ref_vtt.name

    # strip the collection druid from the start
    name = re.sub(r'^.+?_', '', name)

    name = name.replace("mp4.en", "_cap")

    return ECHOLABS_VTTS / name


def get_stats(html_file):
    doc = soup(html_file.open(), "html.parser")
    stats = {}
    for tr in doc.select("table.stats tr"):
        if tr.has_attr("class"):
            key = tr["class"][0]
            val = tr.select("td")[1].text.strip()
            stats[key] = val

    return stats


def analyze(csv_output, ref_vtt, target_vtt):
    diff_file = OUTPUT / target_vtt.parent.name / f"{target_vtt.name}.html"
    diff_file.parent.mkdir(parents=True, exist_ok=True)

    with diff_file.open("w") as html_output:
        html = vttdiff.diff(
            [ref_vtt.open().read(), target_vtt.open().read()],
            titles = [ref_vtt.name, target_vtt.name]
        )
        html_output.write(html)

    stats = get_stats(diff_file)

    csv_output.writerow({
        "reference": ref_vtt.name,
        "target": target_vtt.relative_to("data").as_posix(),
        "diff": f"https://sul-dlss-labs.github.io/vtt-comparison/{diff_file.relative_to("docs").as_posix()}",
        **stats
    })


def write_html() -> str:
    doc = soup(
        """
        <html>
          <head>
            <style>
              table {
                border: thin solid;
              }
              td, th {
                border-bottom: thin solid;
              }
            </style>
          </head>
          <body>
            <h1>webVTT Analysis</h1>
            <p>
               The table below is also available as a <a href="index.csv">CSV</a>.
            </p>
            <table>
              <thead>
                <th>Reference</th>
                <th>Target</th>
                <th>WER</th>
                <th>MER</th>
                <th>WIL</th>
                <th>WIP</th>
                <th>Hits</th>
                <th>Subs</th>
                <th>Ins</th>
                <th>Del</th>
                <th>Diff</th>
              </thead>
            </table>
          </body>
        </html>
        """,
        "html.parser"
    )

    table = doc.select_one("table")

    for row in csv.DictReader((OUTPUT / "index.csv").open("r")):
        table.append(
            soup(
                f"""
                <tr>
                  <td>{row["reference"]}</td>
                  <td>{row["target"]}</td>
                  <td>{row["wer"]}</td>
                  <td>{row["mer"]}</td>
                  <td>{row["wil"]}</td>
                  <td>{row["wip"]}</td>
                  <td>{row["hits"]}</td>
                  <td>{row["substitutions"]}</td>
                  <td>{row["insertions"]}</td>
                  <td>{row["deletions"]}</td>
                  <td><a href="{row["diff"]}">{row["diff"]}</a></td>
                </tr>
                """,
                "html.parser"
            )
        )

    with (OUTPUT / "index.html").open("w") as html:
        html.write(doc.prettify())
        

if __name__ == "__main__":
    main()

