# Phase 5 — Recorded NFR Test Results

Date: 19 December 2026. Test environment: Smart Health & Fitness Tracker running in Docker on the team's machine. Original screenshots and recorded measurements accompany this verification record for the preceding build, before the manual-food enhancement.

| NFR | Test performed | Observed result |
|---|---|---|
| NFR-01 — Performance | Twenty Daily Summary request-duration measurements using browser Network tools | 20/20 requests within 2,000 ms; average 21.452 ms; min 1.04 ms; max 45 ms |
| NFR-02 — Security | Password hashing, password verification, automated access checks | scrypt algorithm; no plaintext password in tested account; correct password accepted; incorrect password rejected; selected access tests passed |
| NFR-03 — Usability | Five participants independently logged a meal | 5/5 within 120 seconds; mean 34.2 seconds; PASS |
| NFR-04 — Reliability | Automated tests exercising input validation and data persistence | 26/26 tests passed in 20.46 seconds; tested invalid-input scenarios passed |
| NFR-05 — Compatibility | Dashboard rendering in Chrome and Edge desktop; Chrome responsive device viewport | Dashboard rendered at desktop sizes and responsive 400 × 848; cards arranged in one column in mobile view |

## NFR-01 — Performance
Metric: browser Network request duration (milliseconds). Test page: Daily Summary. Twenty attempts provided by the team:
19, 45, 21, 22, 27, 19, 30, 21, 1.04, 20, 20, 21, 34, 17, 17, 13, 20, 21, 19, 22 ms.

- Attempts: 20
- Mean: 21.452 ms
- Minimum: 1.04 ms
- Maximum: 45 ms
- Requests within 2,000 ms: 20/20 (100%)

Network screenshot: status 200, cache disabled, no throttling. The reported metric is request duration. Evidence: Performance_Request_Timings.csv and screenshots 01–02.

## NFR-02 — Security
The team inspected the password hash and verified password handling for a test account inside Docker:
- Hash algorithm: scrypt:32768:8:1
- Stored as plaintext: False
- Correct password verified: True
- Wrong password rejected: True

The automated test suite also confirmed a cross-user workout edit GET was denied (404), unauthorized private routine access was denied (403), a form without CSRF token was rejected (400), and unauthenticated progress access redirected to login. Evidence: screenshots 03–05.

## NFR-03 — Usability
The team confirmed five anonymous participants independently completed the meal-logging task.

| Participant | Elapsed (seconds) | Without help | Time criterion |
|---|---:|---|---|
| T01 | 30 | Yes | PASS |
| T02 | 35 | Yes | PASS |
| T03 | 33 | Yes | PASS |
| T04 | 40 | Yes | PASS |
| T05 | 33 | Yes | PASS |

Five out of five met the 120-second threshold, exceeding the requirement of at least four. Average 34.2 seconds; minimum 30; maximum 40. Evidence: Usability_Timings.csv (team-reported observations).

## NFR-04 — Reliability
The team ran the complete automated test suite inside Docker:
- Platform: Linux, Python 3.12.16, pytest 8.3.4.
- Collected and passed: 26 tests.
- Execution time: 20.46 seconds.
- Assertions include rejection of nonfinite and zero weight, huge workout duration, and invalid meal quantity; database count assertions verify no malformed rows persisted in the tested scenarios.

Evidence: screenshot 05, Automated_Test_Result.txt.

## NFR-05 — Compatibility
The supplied screenshots show dashboard rendering on:
- Chrome desktop: grid of dashboard cards.
- Edge desktop: grid of dashboard cards.
- Chrome responsive emulation (400 x 848): vertically stacked cards. The decorative welcome graphic crosses part of the text.

Evidence: original screenshots 06–09. Test scope: dashboard visual rendering.
