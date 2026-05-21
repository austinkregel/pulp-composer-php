# Contributing

This project follows the **Pulp Project** expectations for contributions, including how **AI-generated** and **AI-assisted** work is handled.

Open source software has adapted to many changes in technology; AI-generated and AI-assisted content is another chapter in that history. The Pulp Project **allows** the use of such content when it follows the guiding principles of open source development and the project’s own policies and licenses. We aim to keep an open, collaborative, and inclusive environment for contributors, partners, and stakeholders.

**Human involvement is required on both sides:** contributors must review any code that was produced with AI assistance, and the review path always includes a human engineer who inspects changes, requests updates, and merges work. The project **reserves the right to deny any contribution** for any reason.

## Rules for code contributions

### 1. Disclose AI use in commit messages

Every contributor must **state in the commit message** whether AI was used to create the change. The contributor is **fully responsible** for what they submit.

Use a label that reflects how the work was produced, for example:

- `Assisted-by: <Tool>` — e.g. human-authored with AI assistance  
- `Generated-by: <Tool>` — e.g. predominantly machine-generated, then reviewed  

Choose wording that matches the actual process so reviewers have full transparency. The commit message should also make clear **what problem is being solved** or **what improvement is being made** when that is not obvious from the diff alone.

### 2. Copyrighted material and permission

If a contribution includes **any copyrighted material**, the author must **confirm they have permission** to use it from the rights holders.

Acceptable evidence includes an open source license, a public domain declaration, or other proof that satisfies the Pulp Project’s licensing policy. That evidence must be **available before** the contribution is accepted (e.g. in the PR description, linked license file, or upstream reference as appropriate).

### 3. Open source and project policy

All contributions—including those involving AI—must comply with the **definition of open source** and with **applicable Pulp Project policies and licenses** (for this repository, see [LICENSE](LICENSE) and project documentation).

## Further reading

- [Pulp plugin development](https://pulpproject.org/pulpcore/docs/dev/guides/plugin-walkthrough)
