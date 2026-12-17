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


def create_quota():
    path = "/Users/davidocean/github_repo/fde_sanbox/w4/eval/quota.tsv"
    with open(path, mode="w", newline="", encoding="utf-8") as f:
        tsv_write = csv.writer(f, delimiter="\t")
        for i in range(31):
            if i == 0:
                tsv_write.writerow(["qid", "layer", "source"])
                continue

            qid = "q" + (("0" + str(i)) if i < 10 else str(i))
            layer = ""
            source = ""
            if i <= 15:

                layer = "normal"
                source = "doc"
            elif i > 15 and i <= 21:
                layer = "boundary"
                source = "doc"
            elif i > 21 and i <= 27:
                layer = "anomaly"
                source = "hard"
            else:
                layer = "ood"
                source = "hard"
            tsv_write.writerow([qid, layer, source])


if __name__ == "__main__":
    main()
    # create_quota()
