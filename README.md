# CI/CD Quality, Security & Performance Pipeline

A small Flask application used as a vehicle to demonstrate a CI/CD pipeline with
unit testing, static code quality analysis, load testing, security scanning,
secrets management, and policy-as-code.

## Project Structure

```
.
├── app/
│   ├── app.py              # Flask application (reads secrets from env vars)
│   └── calculator.py        # Module under test
├── tests/
│   └── test_calculator.py   # pytest unit tests (Part 1)
├── locust/
│   ├── locustfile.py         # Locust load test script (Part 2)
│   └── loadtest.js           # k6 load test script (Part 2, alternative)
├── policy/
│   ├── docker_tag.rego              # OPA policy: disallow ":latest" tags (Part 5)
│   ├── resource_limits.rego         # OPA policy: require k8s resource limits (bonus)
│   └── k8s-deployment-example.yaml  # Sample manifest validated against the policy
├── docs/
│   └── load_test_results.csv # Raw Locust results (Part 2 deliverable)
├── .github/workflows/ci.yml # GitHub Actions pipeline tying it all together
├── Dockerfile
├── sonar-project.properties  # SonarCloud config (Part 1)
├── .env.example               # Documents required env vars (Part 4)
└── requirements.txt
```

---

## Part 1: Unit Testing & Code Quality

**Tools used:** `pytest`, `pytest-cov`, SonarCloud

- `tests/test_calculator.py` has 11 unit tests covering `add`, `subtract`,
  `multiply`, `divide` (including divide-by-zero), `is_palindrome`, and
  `average` (including the empty-list edge case).
- The `test-and-quality` job in `.github/workflows/ci.yml` runs
  `pytest --cov=app --cov-report=xml` on every push/PR, then feeds the
  coverage report into the SonarCloud scan action.

**How to reproduce locally:**
```bash
pip install -r requirements.txt
pytest tests/ -v --cov=app --cov-report=term-missing
```
Result: **11 passed**, `calculator.py` at **100% line coverage**.

### SonarCloud setup
1. Create a SonarCloud account, import the GitHub repo.
2. Add `SONAR_TOKEN` as a GitHub Actions secret (Settings → Secrets → Actions).
3. `sonar-project.properties` at the repo root configures the project key,
   org, source folders, and coverage report path.
4. Every push triggers the `SonarSource/sonarcloud-github-action` step in
   the CI job, which publishes a Quality Gate report on the SonarCloud
   dashboard (screenshot this dashboard for your submission).

### Before / after: 2 fixed issues
The git history in this repo shows this concretely — commit
`"Initial version of calculator module"` contains the flawed code, and the
following commit fixes it. Issues fixed:

1. **Bare `except: pass` in `divide()`** — silently swallowed every
   exception (including unrelated bugs), which Sonar flags as a code smell
   / potential bug ("exceptions should not be handled with generic
   catch-all blocks"). **Fix:** explicitly check `b == 0` and raise a
   descriptive `ValueError`.
2. **Mutable default argument `def average(numbers=[])`** — a classic
   Python bug: default arguments are evaluated once, so a mutable default
   is shared and can silently accumulate state across calls. **Fix:**
   require the argument and raise `ValueError` on an empty list instead.
3. *(Bonus third fix)* Manual string concatenation in a loop
   (`s = s + c`) inside `is_palindrome()` is an inefficient pattern flagged
   as a performance code smell. **Fix:** replaced with `"".join(...)`.

Run `git log --oneline` and `git diff HEAD~1 HEAD -- app/calculator.py` to
see the exact diff for your report.

---

## Part 2: Load Testing

**Tool used:** Locust (k6 script also included as an alternative, and wired
into the CI pipeline's `load-test` job).

**Test design:** 100 virtual users, ramping up over ~1 minute, hitting
`/health`, `/calculate`, `/palindrome`, and `/average`.

**How to run it locally:**
```bash
pip install locust
API_KEY=dummy DB_PASSWORD=dummy python app/app.py &
cd locust
locust -f locustfile.py --host=http://localhost:5000 --headless -u 100 -r 20 --run-time 30s --csv=results
```

### Results summary (actual run, see `docs/load_test_results.csv`)

| Metric | Value |
|---|---|
| Total requests | 1,912 |
| Failures | 0 (0.00%) |
| Requests/sec | ~64 req/s |
| Median response time | 3 ms |
| p95 response time | ~22 ms |
| p99 response time | ~47 ms |
| Max response time | 94 ms |

**Interpretation:** at 100 concurrent virtual users the app had a **0%
failure rate** and kept 95% of responses under ~22ms, well within the
`p(95)<500ms` threshold defined in the k6 script. Because this is Flask's
built-in dev server (single process), a production deployment would put
this behind a WSGI server (gunicorn) with multiple workers for real traffic,
but this establishes a healthy performance baseline.

---

## Part 3: Security in CI/CD

**Tools used:** Trivy (Docker image + filesystem scan, wired into CI),
`pip-audit` (dependency vulnerability scan, run locally to produce the
report below since it doesn't require network access to a private
distribution endpoint).

The CI pipeline's `security-scan` job:
1. Builds the Docker image.
2. Runs `aquasecurity/trivy-action` against the filesystem (dependency
   manifests) and again against the built image, for `CRITICAL`/`HIGH`
   severities.

### Vulnerabilities identified (actual scan output)
Running `pip-audit -r requirements.txt` against the original pinned
versions found:

| Package | Version | Advisory | Issue | Fixed in |
|---|---|---|---|---|
| flask | 3.0.3 | PYSEC-2026-2151 | Missing `Vary: Cookie` header on session access can lead to sensitive session data being cached by an intermediate proxy | 3.1.3 |
| pytest | 8.3.3 | PYSEC-2026-1845 | Predictable `/tmp/pytest-of-{user}` directory naming allows local privilege/DoS issues on shared Unix hosts | 9.0.3 |

### Fix applied
`requirements.txt` was updated to pin the patched versions:
```diff
- flask==3.0.3
- pytest==8.3.3
+ flask==3.1.3
+ pytest==9.0.3
```
Re-running `pip-audit -r requirements.txt` afterwards reports
**"No known vulnerabilities found"**, and the full test suite still passes
(11/11) against the upgraded versions — confirming the fix didn't break
anything.

**Docker image scanning:** the `Dockerfile` also mitigates common
image-level findings by using a slim, pinned base image (`python:3.12.3-slim`
rather than the much larger, higher-CVE-surface default image) and by
running the app as a non-root `appuser` rather than root.

---

## Part 4: Secrets Management

**No secrets are hardcoded anywhere in this repository.**

`app/app.py` reads all sensitive configuration from environment variables:
```python
API_KEY = os.environ.get("API_KEY")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
```

- **Local development:** copy `.env.example` to `.env`, fill in real values.
  `.env` is listed in `.gitignore` so it can never be committed.
- **CI/CD:** secrets (`SONAR_TOKEN`, and in a real deployment `API_KEY` /
  `DB_PASSWORD`) are stored in **GitHub Actions → Settings → Secrets and
  variables → Actions**, and injected into the workflow via
  `${{ secrets.SONAR_TOKEN }}` — they never appear in logs or in the
  repository.
- **Kubernetes (if deployed there):** `policy/k8s-deployment-example.yaml`
  shows secrets being injected via `secretKeyRef` from a Kubernetes
  `Secret` object, not as plain environment values in the manifest.

---

## Part 5: Policy as Code

**Tool used:** Open Policy Agent (OPA)

Two Rego policies are included:

1. **`policy/docker_tag.rego`** — denies any image reference that uses the
   `:latest` tag or has no tag at all (which implicitly resolves to
   `latest`). This is enforced automatically in the CI `policy-check` job,
   which extracts the `FROM` line from the `Dockerfile` and evaluates it
   against this policy.
   - Verified: `python:latest` → **denied** with an explanatory message.
   - Verified: `python:3.12.3-slim` (the tag actually used in this repo's
     `Dockerfile`) → **passes** (empty deny set).

2. **`policy/resource_limits.rego`** *(bonus)* — denies any Kubernetes
   container spec that is missing a CPU or memory limit, using
   `policy/k8s-deployment-example.yaml` as the input under test.
   - Verified against the example manifest (which does define
     `resources.limits`) → passes.
   - Verified against a modified copy with limits stripped out → correctly
     flags the missing CPU and memory limits.

Run it yourself:
```bash
opa eval --input policy/k8s-deployment-example.yaml \
  --data policy/resource_limits.rego "data.kubernetes.resources.deny" --format pretty
```

---

## Steps Performed (summary)

1. Built a small Flask app (`app/app.py`) with one clearly testable module (`calculator.py`).
2. Wrote 11 pytest unit tests, achieving 100% coverage of that module.
3. Introduced a deliberately flawed first commit, then fixed 3 Sonar-style
   issues in a follow-up commit (bare except, mutable default arg,
   inefficient string concatenation), giving a real before/after diff.
4. Set up SonarCloud config (`sonar-project.properties`) and wired the scan
   into GitHub Actions.
5. Wrote a Locust load test (100 VUs) and a k6 equivalent; ran it against the
   live app locally and captured real metrics (0% failure rate, ~64 req/s,
   p95 ~22ms).
6. Added a Trivy scanning stage to CI (filesystem + Docker image) and ran
   `pip-audit` locally, which found 2 real CVEs in pinned dependencies;
   bumped `flask` and `pytest` to patched versions and re-verified.
7. Removed all hardcoded secrets; the app reads `API_KEY`/`DB_PASSWORD` from
   environment variables, documented in `.env.example`, with real values
   stored as GitHub Actions secrets (or a Kubernetes `Secret` in
   production).
8. Wrote two OPA/Rego policies (disallow `:latest` tags, require k8s
   resource limits), tested both against passing and failing inputs, and
   added a `policy-check` job to the CI pipeline.

## Tools Used
Python, Flask, pytest, pytest-cov, SonarCloud, Locust, k6, Docker, Trivy,
pip-audit, Open Policy Agent (OPA/Rego), GitHub Actions.

## Key Learnings
- Small, focused unit tests plus a coverage gate catch real bugs (the
  mutable-default-argument bug in `average()` is a genuine, common Python
  pitfall, not a contrived example).
- Static analysis (Sonar) and dependency scanning (Trivy/pip-audit) look at
  two different layers of risk — code smells/bugs in *your* code vs. known
  CVEs in *third-party* packages — and a mature pipeline needs both.
- Load testing early, even with a simple script and 100 virtual users, gives
  a concrete performance baseline to compare against after future changes.
- Policy-as-code (OPA) turns tribal knowledge ("we don't use `:latest` in
  production") into an automated, testable, version-controlled gate instead
  of a rule people have to remember.
- Secrets management is as much about process (where secrets live, who can
  see them, what's git-ignored) as it is about code (`os.environ.get(...)`).
