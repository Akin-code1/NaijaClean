# Data sources and limitations

Geographic names and aliases in src/naijaclean/areas.json are adapted from
[naija-data by Akanji Oluwaseun Gabriel](https://github.com/asgatcreation/naija-data),
version 1.0.0, data 2026-10-16, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
NaijaClean selects and groups names and aliases, removing four conflicting aliases.
This data retains CC BY 4.0. The MIT license covers NaijaClean software.

## Geography

[PyPI source release](https://pypi.org/project/naija-data/1.0.0/) records INEC CVR, OCHA COD-AB Nigeria and the 1999 Constitution among its sources. [INEC](https://inecnigeria.org/about/state-offices/) reports 36 states plus FCT and 774 LGA offices. The snapshot includes six FCT councils. It is a secondary register. Tests check every bundled relationship and counts, without independently certifying every spelling against legislation.

To regenerate, run `python -m pip download --no-deps --only-binary=:all: naija-data==1.0.0` then `python tools/extract.py naija_data-1.0.0-py3-none-any.whl`. The tool pins the wheel SHA-256. Each array contains canonical state, aliases and a list of LGA name/alias pairs. Hyphens and spaces compare equally. FCT and Abuja are state-field aliases and AMAC is Abuja Municipal. No city-to-LGA inference. Aliases that would redirect Kauru, Ilorin West, Akoko South West or Ibadan North West to another LGA were removed. Review administrative changes before refreshing.

## Telephone metadata

[phonenumberslite](https://pypi.org/project/phonenumberslite/) 9.0.46 was tested. It supplies the Python port of [Google libphonenumber](https://github.com/google/libphonenumber), Apache 2.0. Metadata is read through the dependency. Pin the tested version for reproducible audits. Metadata may lag allocations. [NCC portability guidance](https://consumer.ncc.gov.ng/articles/106-mobile-number-portability-key-things-to-know) explains why a prefix cannot establish a current provider.

## Related software and name check

[naija-data](https://github.com/asgatcreation/naija-data) provides record lookups and validation. [django-naija](https://pypi.org/project/django-naija/) integrates Nigerian fields into web applications. NaijaClean combines row-preserving table normalization, missingness, duplicate evidence and weighted offline reporting. The PyPI JSON endpoint for naijaclean returned HTTP 404 during preparation. Search found no clear same-name Python project. Neither check reserves the name or provides trademark clearance.
