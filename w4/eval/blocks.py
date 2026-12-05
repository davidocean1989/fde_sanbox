import csv
import os


def main():
    path = "/Users/davidocean/github_repo/fde_sanbox/w4/data"
    tsvfile = "/Users/davidocean/github_repo/fde_sanbox/w4/eval/blocks.tsv"

    with open(tsvfile, mode="w", newline="", encoding="utf-8") as f:
        tsv_write = csv.writer(f, delimiter="\t")
        for root, dirs, files in os.walk(path):
            for file in files:
                filepath = os.path.join(root, file)
                block_id = os.path.splitext(file)[0]
                tsv_write.writerow([block_id, filepath])


if __name__ == "__main__":
    main()
