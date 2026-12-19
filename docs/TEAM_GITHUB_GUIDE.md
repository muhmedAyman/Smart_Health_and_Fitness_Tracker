# GitHub Workflow for Phase 5

This repository contains one integrated application. Team members can divide implementation, review, testing, documentation, and integration tasks separately, but the final submission should remain one clean, runnable project. Do not add duplicate per-member copies of the application inside this repository.

## Recommended workflow

1. Pull the latest `main` branch before starting work.
2. Create a clearly named feature branch for the task being implemented.
3. Make focused changes in the existing project structure; avoid duplicating shared files or creating parallel copies of the same module.
4. Run the relevant tests locally, then run the complete test suite from the project root.
5. Commit the changes with a message describing the actual work performed.
6. Push the branch and open a pull request against `main`.
7. Review the pull request for conflicts, regressions, and documentation updates before merging.
8. After all work is merged, run the full test suite and Docker build on `main`, then create the final submission ZIP from that exact state.

## Shared-file coordination

The following files affect multiple features and should be coordinated before editing:

- `src/app/models.py`
- `src/app/__init__.py`
- `config.py`
- `requirements.txt`
- `schema.sql`
- shared templates such as `src/app/templates/base.html`

Keep the SQLite configuration consistent across local development, tests, and Docker. Never commit `.env`, database files, passwords, or production secrets.

## Final integration checklist

- [ ] All feature branches are merged into `main`.
- [ ] No duplicate project copies or temporary contribution folders remain.
- [ ] `pytest` completes successfully.
- [ ] Docker image builds successfully.
- [ ] GitHub Actions is green for the final `main` commit.
- [ ] NFR measurements and screenshots are genuine and recorded in `docs/evidence/`.
- [ ] README and technical documentation match the final implementation.
- [ ] Final ZIP is generated from the final `main` commit.
