# PULSEmech — What a failed link check can establish

*Relation Validity Error (RVE) · Six observed cases · 28 December 2026 · v0*

Two links failed in the source tree. The published site contained both target
files. **Every byte of the page containing the links stayed the same.** The
directory in which the page was read determined where the links pointed.

This is one of two paired counterexamples in [Link check #5291](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52276542604/job/161666099493).
The other concerns GitHub Actions artifacts. Four further cases compare the
failed requests with separate observations of the intended objects.

The scheduled job failed. That result stands. An RVE would arise if a reader
used one of its observations to decide a different question without showing
that the observation suffices. The evidence gives no reason to attribute
such an inference to Lychee.

## What the job measured

Lychee v0.24.2 ran on [commit 18b224b](https://github.com/HKati/pulse-release-gates-0.1/commit/18b224b0f635c9cf7956db45afea4834117c45ae).
Run `52276542604/1` started at 10:32:10 UTC. Job `161666099493` reported
exit code 2 at 10:36:07 UTC. Of 3,042 locations, 2,978 succeeded, 10 were
excluded and 54 had errors. The summary records 1,719 distinct addresses
and zero timeouts. Its 60 redirects are a separate count.

| Case | Recorded result | Locations | Distinct addresses | Cached repeats | Separate question |
| --- | --- | ---: | ---: | ---: | --- |
| E01 · Actions | HTTP 307 then 404 | 43 | 40 | 3 | Does the run list this ID later? |
| E02 · ORCID | HTTP 403 | 5 | 1 | 4 | Can a browser display the record for this ID? |
| E03 · DOI badge | HTTP 301 then 404 | 2 | 1 | 1 | Does the DOI resolve to the software record? |
| E04 · Debian | HTTP 404 | 1 | 1 | 0 | Does the specified source version contain the file? |
| E05 · Turing | TLS certificate expiry | 1 | 1 | 0 | Does the publisher identify the paper? |
| E06 · Pages | Local file lookup failed | 2 | 2 | 0 | Does the publication contain the target index? |
| **Total** | | **54** | **46** | **8** | |

The 46 addresses comprise 44 HTTPS URLs and two local file URIs. Each cache
hit contributes a source location without another independent request.
The [preserved error list](../../preservation/rve_artifact_accessibility_v0/lychee_report_errors.txt)
gives the exact addresses, positions and messages. The sample consists of
errors selected from one run. It cannot estimate a general failure rate.

## When does an observation suffice?

Use the [repository's RVE criterion](../PULSEMECH_RELATION_VALIDITY_ERROR_TWO_PROJECTIONS_v0.md#a-test-for-one-form-of-rve).
Choose a domain of states, the information retained by a measurement
`R`, and one question `q` with a definite answer for each state. A pair
satisfying the following condition disproves sufficiency on that domain.

```math
R(x)=R(y) \quad\text{and}\quad q(x)\ne q(y).
```

A deterministic rule that sees only the retained information must return
the same answer for both states. At least one answer will be wrong.
E01 and E06 each supply a pair. The two cases use different questions
and different representations.

The [ten-state supplement](PULSEMECH_RVE_TEN_STATE_v0.md) shows why a
single positive follow-up can refute a particular negative inference,
while a matched pair can rule out every deterministic decision based on
the retained information. It gives a one-step example and counts all
such pairs in the selected finite component.

### E01 · One HTTP status sequence, two listing outcomes

A state joins an uncached request to the complete later API listing for
that request's repository and run. The join uses the run and artifact IDs.
The measurement retains just the ordered status pair. The question asks
whether the artifact ID appears in that captured listing.

| Artifact ID | Source run | HTTP sequence | In later listing |
| --- | --- | --- | --- |
| `15943218446` | `47545605275/1` | 307 → 404 | Yes |
| `12110163479` | `39057898256/1` | 307 → 404 | No |

Across the 17 source runs, 24 of the 40 IDs appeared with `expired=false`
and 16 were absent from the returned lists. An incomplete listing stops
the replay. Absence from a list leaves deletion unproved.

The 659-byte B2 archive for the first row matched its upload digest.
This was the only archive among the 40 IDs checked separately at the byte
level. The [E01 record](PULSEMECH_RVE_ARTIFACT_ACCESSIBILITY_v0.md)
gives the exact times, digest, listing checks and preserved inputs. The
time gap between the HTTP and API observations matters. The result concerns
later listing membership, with the original service state left open.

### E06 · The same HTML in two directory trees

A state consists of a file tree, the page's location in that tree and a
selected relative link. For each of the two links, hold the complete HTML
bytes and the link text fixed. These together are `R`. Define `q` by one
rule in both trees. Starting in the directory containing the page, follow
the relative path and test whether a regular file named `index.html`
exists there.

The source page is [docs/pulsemech_root_landing.html, lines 234–235](https://github.com/HKati/pulse-release-gates-0.1/blob/18b224b0f635c9cf7956db45afea4834117c45ae/docs/pulsemech_root_landing.html#L234-L235).
The publisher places the same 8,260 bytes at the site root as `index.html`.
The page has no HTML base override. Both columns below use commit
`18b224b0f635c9cf7956db45afea4834117c45ae`.

| Relative address | Source, relative to `docs/` | Publication, relative to site root |
| --- | --- | --- |
| `diagnostics/` | Target directory absent, q = 0 | `diagnostics/index.html`, 1,406 bytes, q = 1 |
| `paradox/core/v0/` | Target directory absent, q = 0 | `paradox/core/v0/index.html`, 481 bytes, q = 1 |

Lychee checked the local directory addresses. The paired test uses the
explicit index-file rule above to compare both trees. Each row supplies
a witness. Even retaining the entire page leaves out the surrounding tree.

#### Publication records

All times below are UTC on 28 December 2026.

| Start | Run | Commit | Result |
| --- | --- | --- | --- |
| 03:35:36 | [Pages 52217989466/1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52217989466/job/161477004044) | `fe0dd22` | Deployed artifact `18019645823` |
| 10:32:10 | [Link check 52276542604/1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52276542604/job/161666099493) | `18b224b` | Both local lookups failed at 10:35:42 |
| 11:51:04 | [Pages 52289007296/1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52289007296/job/161707609315) | `18b224b` | Deployed artifact `18046817927` |

The [publisher workflow](https://github.com/HKati/pulse-release-gates-0.1/blob/18b224b0f635c9cf7956db45afea4834117c45ae/.github/workflows/publish_report_pages.yml)
copies the landing page, mounts the Paradox Core bundle and builds the
diagnostics index. The later ZIP contains a source binding whose upstream
tree is `393ae1135e18e8a71cd749d39ba4cba767ab0df7`. The checker reconstructs
this Git tree identifier from the recorded root entries, follows the
`docs` tree and checks the landing blob. It reads the published files
from the actual archive selected for deployment.

The earlier publication supplies a separate comparison. The two ZIPs
have different digests. The three selected HTML files are byte-identical
across the two ZIPs. The [E06 result](../../preservation/rve_pages_layout_v0/verification.json)
records sizes and digests for each file.

Later that day a browser displayed both *PULSE diagnostics* and
*Paradox Core Reviewer Card v0*. The job made local file lookups for these
two links. The public HTTP response at 10:35:42 and continuity between
deployments remain unknown.

## Four separate follow-up observations

These cases each have a positive observation for the question in the last
column of the first table. They supply no second state with a different
answer to that same question. We therefore report them separately from
the paired counterexamples. All observations below were made on 28 December
2026 after the job.

### E02 · ORCID profile

One request from `CITATION.cff` received 403. Four further locations
reused it. A browser later displayed Katalin Horvat's public profile for
`0009-0001-9745-3764` and eight works. This identifies the record as
displayed. The cause of the earlier refusal and the accuracy of individual
profile claims remain outside the observation.

### E03 · DOI badge and destination

The [HTML](https://github.com/HKati/pulse-release-gates-0.1/blob/18b224b0f635c9cf7956db45afea4834117c45ae/docs/index.html#L134-L136)
and [README](https://github.com/HKati/pulse-release-gates-0.1/blob/18b224b0f635c9cf7956db45afea4834117c45ae/README.md#L1584)
use a badge image inside a link. The image request ended in 404. Following
[the DOI](https://doi.org/10.5281/zenodo.17373002) in a browser reached
Zenodo record `17373002`, *PULSE: Deterministic Release Gates for Safe &
Useful AI*. The record displayed version `1.0.2`. The listed ZIP filename
contained `v1.0.3`. We preserve both strings as displayed and draw no
conclusion about the ZIP contents.

### E04 · A specific Debian source file

The raw source URL for `devscripts 2.26.15` returned 404. We obtained the
[archived source package](https://snapshot.debian.org/package/devscripts/2.26.15/)
and read its regular member in memory. The archive size, SHA-1 and SHA-256
match the [7 November 2026 Debian FTP Masters record](https://tracker.debian.org/news/1820817/accepted-devscripts-22615-source-into-unstable/).
The member digest is a separate measurement from that archive.

| Object | Bytes | SHA-256 |
| --- | ---: | --- |
| `devscripts_2.26.15.tar.xz` | 1,128,540 | `8eb4b5074d998fbdfb4c2b8912d073e8308d1b9628b12b0dbb59af0ec189159c` |
| `devscripts/scripts/debrebuild.pl` | 28,931 | `53a98e5ed34575fc3cb54b1d8506cba9a4782f66315d60936a3003caf5622390` |

The archive establishes that this version includes the named file. No
Debian code was run. The old URL's historical bytes and the signature
on the source control file remain unchecked.

### E05 · TLS and the cited paper

Lychee reported an expired TLS certificate for the University of Virginia
PDF endpoint. The [publisher's record](https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/plms/s2-42.1.230)
identifies A. M. Turing's *On Computable Numbers, with an Application to
the Entscheidungsproblem*, Proceedings of the London Mathematical Society,
s2-42(1), 230–265, DOI `10.1112/plms/s2-42.1.230`. The record supports
the bibliographic identification. The specific PDF's bytes remain unchecked.

## Evidence and offline replay

Each directory below includes a separate SHA-256 inventory.

- [E01](../../preservation/rve_artifact_accessibility_v0/) contains the original B2 ZIP,
  listing captures, log excerpts and the complete error section of the Lychee
  report. The unrelated redirect appendix contained a signed URL and is
  omitted. The original report archive digest is preserved.
- [E06](../../preservation/rve_pages_layout_v0/) contains both original Pages
  ZIPs, the unchanged source HTML stored as text, Git entries and excerpts
  covering upload, deployment and the two local failures. Files in these ZIPs
  describe historical runs. They have no current decision authority.
- [The combined record](../../preservation/rve_link_check_5291_v0/) includes
  [source excerpts and job lines](../../preservation/rve_link_check_5291_v0/external_inputs.json),
  [dated observations and source URLs](../../preservation/rve_link_check_5291_v0/follow_up.json)
  and the [expected result](../../preservation/rve_link_check_5291_v0/verification.json).
- The [finite calculation](../../preservation/rve_ten_state_v0/verification.json)
  records the ten states, transitions, paths and counts for all 20 ordered
  choices of distinct labels. It uses no service observations.

Run the [study checker](../../tools/check_rve_link_check_5291_v0.py), the
[finite model checker](../../tools/check_rve_ten_state_v0.py) and the four
test modules from the repository root or the unpacked study directory.
They use the Python 3.11+ standard library.

```bash
python3 -I -S -B tools/check_rve_link_check_5291_v0.py
python3 -I -S -B tools/check_rve_ten_state_v0.py
python3 -I -S -B -m unittest discover -s tests -p 'test_check_rve_*_v0.py'
```

The study checker verifies the pinned inventories, reconstructs the
[artifact](../../tools/check_rve_artifact_accessibility_v0.py) and
[Pages](../../tools/check_rve_pages_layout_v0.py) results, matches the 54
report locations to timestamped job entries and checks the aggregate result
byte for byte. It checks the preserved fields for E02–E05 without repeating
the public requests. With a local copy of the exact Debian file, the following
command additionally checks both E04 digests and the archive member.

```bash
python3 -I -S -B tools/check_rve_link_check_5291_v0.py --debian-tar devscripts_2.26.15.tar.xz
```

The Debian archive is external. No live service or secret is needed for the
default replay. An offline match depends on the trusted checker and captured
records. It cannot independently authenticate the providers or reconstruct
unrecorded service state.

**Scope.** This study has `authority_effect=none`. The original failure,
link policy, qualification workflows, required gates and release decisions
remain unchanged.
