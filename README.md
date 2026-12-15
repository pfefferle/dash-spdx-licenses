# dash-spdx-licenses

dash-spdx-licenses is a docset for [Dash](https://kapeli.com/dash) with the [SPDX License List](https://spdx.org/licenses/): all licenses, the exceptions and the deprecated identifiers.

![](screenshot.png)

## Installing

Open the preferences of Dash, switch to `Downloads`, click `+` and enter the feed URL
`https://raw.githubusercontent.com/pfefferle/dash-spdx-licenses/master/SPDX_Licenses.xml`.

## Build

The build needs git and Python 3 with the packages from `requirements.txt` (`$ pip install -r requirements.txt`).

`$ ./build.py` downloads the licenses to `cache`, generates `SPDX_Licenses.docset` and packs `SPDX_Licenses.tgz`. With `--cached` it uses the licenses of the last download.

The licenses are part of the [license-list-data](https://github.com/spdx/license-list-data) repository, the build uses the latest version of the list.

## Release

The "Release docset" workflow checks for a new version of the [SPDX License List](https://github.com/spdx/license-list-data/releases) every week. If there is one, it builds the docset, creates the GitHub release with the same version and updates `SPDX_Licenses.xml`, so that Dash offers the update.

To release a version by hand, run the workflow on the `master` branch. Without a version it uses the latest one. The docset always has the content of the latest version. On any other branch, the workflow only builds the docset and attaches it to the run.

## Licenses

The SPDX License List is published under [CC BY 3.0](https://spdx.org/licenses/CC-BY-3.0.html).
