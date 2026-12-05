# Phase 4 — Work Distribution (4 Members)

The team should create one branch per member. The assignments below are separated by feature so that members can work in parallel with minimal file conflicts.

| Member | SRS requirements | Main files / tasks |
|---|---|---|
| Mohamed Ayman | FR-01, FR-02, FR-03 | Authentication: `auth_controller.py`, `helpers.py`, `register.html`, `login.html`, shared navigation in `base.html`; coordinate the shared `models.py` and application integration. |
| Yahia Ayman | FR-04, FR-06 | Profile and goals: `profile_controller.py`, `goal_controller.py`, `profile.html`, `goals.html`; review validation and ownership. |
| Jomana Ashraf | FR-07, FR-08, FR-09 | Workout create/edit/delete: workout form and delete actions in `workout_controller.py`, `workout_form.html`; check that a user cannot modify another user's workout. |
| Mariam Abdelfarrag | FR-10, FR-17 | Workout history and weight tracking: history page/controller section, `progress_controller.py`, `weight.html`; prepare/verify `schema.sql`, `seed.py`, `Phase4_Report.pdf` and manual verification evidence. |

## GitHub steps for every member

1. Start from the latest `master` branch.
2. Create a personal branch:
   - `feature/mohamed-auth`
   - `feature/yahia-profile-goals`
   - `feature/jomana-workouts`
   - `feature/mariam-history-weight`
3. Work only on the assigned features and commit regularly with clear messages, for example `Add user registration` or `Add weight history page`.
4. Push the branch to GitHub.
5. Open a Pull Request from the personal branch into `master`. Explain the feature and how it was checked.
6. Review and merge the PR. **Do not delete the branch after merging.**
7. Before final submission, confirm that all four branches have been merged and that the ZIP matches the latest `master` branch.

## Important coordination note

`models.py`, `base.html`, and the application setup are shared integration points. Agree on changes before editing them. The person integrating the code should merge small PRs one at a time and resolve conflicts rather than allowing everyone to overwrite the same file.
