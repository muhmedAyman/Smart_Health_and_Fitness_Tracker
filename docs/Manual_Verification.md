# Manual Verification Evidence (Phase 4)

Run the app (`python run.py`), perform each check, save a screenshot in `docs/evidence/` (named as in the last column) and mark the result.

| Req. | Check | Expected result | Result | Screenshot |
|---|---|---|---|---|
| FR-01 | Register with a new email and a 6+ character password | Account created, redirected to Login | ☐ Pass ☐ Fail | `fr01_register.png` |
| FR-01 | Register again with the same email | Error: email already registered | ☐ Pass ☐ Fail | `fr01_duplicate.png` |
| FR-02 | Login with correct credentials | Dashboard opens | ☐ Pass ☐ Fail | `fr02_login_ok.png` |
| FR-02 | Login with a wrong password | Error: invalid email or password | ☐ Pass ☐ Fail | `fr02_login_fail.png` |
| FR-03 | Click Logout, then open `/dashboard` | Redirected to Login | ☐ Pass ☐ Fail | `fr03_logout.png` |
| FR-04 | Edit name, height, date of birth, units in Profile | "Profile updated." and values kept | ☐ Pass ☐ Fail | `fr04_profile.png` |
| FR-06 | Save a fitness goal (e.g. weekly workouts = 3) | "Fitness goal saved." and goal listed | ☐ Pass ☐ Fail | `fr06_goal.png` |
| FR-07 | Add a workout (date, type, duration) | Workout appears in history | ☐ Pass ☐ Fail | `fr07_add.png` |
| FR-08 | Edit an existing workout | Updated values shown in history | ☐ Pass ☐ Fail | `fr08_edit.png` |
| FR-09 | Delete a workout | Removed from history | ☐ Pass ☐ Fail | `fr09_delete.png` |
| FR-10 | Open Workouts page with several workouts | Newest first, only my workouts | ☐ Pass ☐ Fail | `fr10_history.png` |
| FR-17 | Add weight records and open Weight page | Records listed, newest first | ☐ Pass ☐ Fail | `fr17_weight.png` |
| Security | Logged in as user B, open user A's `/workouts/<id>/edit` | "Workout not found." | ☐ Pass ☐ Fail | `sec_ownership.png` |

Tested by: ____________________  Date: ____________
