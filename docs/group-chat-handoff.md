# Message to share in the group chat

I finished and merged the project foundation: research design, requirements/feedback checklist, repository structure, environment scaffold, and initial Makefile. No datasets or analyses are done yet, and real Conda installation still needs verification.

Let's work sequentially so each person starts from the previous person's merged work:

1. **Suvan (me): foundation — done.** I will still provide my personal reflection and review the final contribution statement.
2. **Ted: data preparation.** Freeze the three BPD sources, clean events, assign fixed Census tracts, and produce the tested monthly panel.
3. **James: analysis.** Use Ted's panel for descriptive plots, between/within models, calls adjustment, and robustness checks.
4. **Yiwei: report and publication.** Assemble the main report and everyone's real reflections, publish the website/PDF/Binder, and run the final reproduction audit.

Repo: https://github.com/UCB-stat159-f26/final-project-2-team-1

Master prompt: https://github.com/UCB-stat159-f26/final-project-2-team-1/blob/main/docs/master-handoff-prompt.md

Copy the full master prompt into your harness and replace ACTIVE_MEMBER with your name. It includes the context, ownership, file structure, shared interfaces, commit sequence, checks, and handoff instructions. Ted goes next; James and Yiwei should wait until their predecessor's work and completion note are merged into main.

Make each commit specific and meaningful, check it, and push it before the next increment. Use branches and PRs, preserving individual commits when merging. Everyone must supply their own reflection and confirm their contribution description. If you'd prefer a different assignment, let's agree before starting.
