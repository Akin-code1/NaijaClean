# Frequently asked questions

## Why did a valid phone fail?

A spreadsheet may have altered a number, or the installed metadata may predate an allocation. Read phone columns as strings and check the original capture. Validation cannot prove ownership.

## Why is a date ambiguous?

03/04/2025 could mean 3 April or 4 March. Use an order only when the source documents it. Leave mixed sources separate.

## Why is the location still blank?

An unknown state, incomplete pair or conflict needs human review. Inspect the Location status and suggestions. A fuzzy suggestion never updates a record.

## Can I remove all repeats?

Two transactions can have identical fields. Inspect source identifiers, timestamps and matching fields before merging. The library returns evidence and leaves rows in place.

## Will my data leave the machine?

Library operations make no network requests. The CLI and notebooks read local files. Review exported files, notebook outputs and headers before sharing.
