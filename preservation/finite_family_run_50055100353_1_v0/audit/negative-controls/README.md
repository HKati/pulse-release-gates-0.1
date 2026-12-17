# Bounded report-forgery controls

Two copied reports were changed outside the original evidence. Both remain valid against their preserved report schemas. The family report claimed all ten predicates PASS; the Q4 report claimed all 200 eligible latencies and the resulting p95 were 1000 ms, below the unchanged 1500 ms ceiling. Original selected plan and observation bytes were unchanged.

The preserved independent checkers rejected the forged reports with exit code 2 and semantic errors `family_report_mismatch` and `q4_report_mismatch`. Neither wrote a verification receipt.

Exact mutations, argv, Python version, schema identities and outputs are in `commands-and-results.json`. This was a local recorded-byte check on Python 3.12.16; no model generation or native-runtime replay was performed.
