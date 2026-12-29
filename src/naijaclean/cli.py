import argparse
import csv
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="naijaclean")
    parser.add_argument("command", choices=["audit", "clean", "validate"])
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--format", choices=["json", "html", "csv"], default="json")
    parser.add_argument("--order", choices=["reject", "dmy", "mdy"], default="reject")
    args = parser.parse_args(argv)
    try:
        import pandas as pd

        from .tables import audit, clean
    except ModuleNotFoundError:
        parser.error("install naijaclean[tables]")
    try:
        with args.input.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f, strict=True)
            headers = next(reader, [])
            if (
                not headers
                or len(set(headers)) != len(headers)
                or any(not h.strip() or "\x00" in h for h in headers)
            ):
                raise ValueError("expected unique nonempty headers")
            rows = []
            for row in reader:
                if len(row) != len(headers) or any("\x00" in x for x in row):
                    raise ValueError(
                        f"invalid CSV record ending at line {reader.line_num}"
                    )
                rows.append(row)
        df = pd.DataFrame(rows, columns=headers)
        code = 0
        if args.command == "clean":
            if args.format not in ("json", "csv"):
                parser.error("clean produces CSV only")
            if not args.output:
                parser.error("clean requires --output")
            data = clean(df, order=args.order).to_csv(index=False)
        else:
            report = audit(df, order=args.order)
            data = report.export(args.format)
            if args.command == "validate":
                if not report["checked"]:
                    raise ValueError("no recognised fields to validate")
                code = int(any(report["invalid"].values()))
        if args.output:
            with args.output.open("x", encoding="utf8", newline="") as out:
                out.write(data)
        else:
            print(data)
        return code
    except FileExistsError:
        parser.error("output exists, choose another file")
    except (OSError, UnicodeError, csv.Error):
        parser.error("check file access, UTF-8 encoding and CSV quoting")
    except ValueError:
        parser.error(
            "check CSV records and headers, include recognized fields and avoid generated column names"
        )


if __name__ == "__main__":
    sys.exit(main())
