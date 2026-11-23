# Copilot suggestions and open ideas

This file is an inbox for Copilot's unsolicited suggestions, optional
improvements, and open questions about the project. It is not part of the
learner-facing MkDocs site and does not describe implemented behavior. Treat
ideas here as proposals only; do not implement them unless requested.

## Documentation and publishing

- **Keep MkDocs Material for now.** It is already working and is a good fit
  for a Python-first tutorial. Improve the learning sequence and explanations
  before considering a documentation-platform migration.
- **Organize the guide around how visitors learn.** Make the path from setup,
  through the working example, to concepts and reference material easy to
  follow. Label current behavior separately from plans.
- **Revisit Zensical near Material's announced May 2027 end of life.** Check
  migration compatibility and maintenance status at that time; a migration
  is not needed just for novelty.

## Portfolio presentation

- **Keep future modules manageable.** Give each module one main learner
  outcome, a small runnable or inspectable result, named prerequisites,
  explicit out-of-scope topics, and a checkpoint that shows when the learner
  is ready to move on. Introduce unfamiliar tools only when they help achieve
  that outcome; let later modules build on the working result instead of
  turning one module into a tour of the whole stack.
- **Grow the product assistant in small steps.** A candidate progression is:
  Module 1 explains Ollama at a basic conceptual level and uses the existing
  Azure path for an optional single-turn product recommendation; a later
  module adds a simple multi-turn shopping conversation; a subsequent module
  adds carefully bounded backend catalog actions through the UI. Treat these
  as scope proposals, not commitments: choose one learner outcome and
  completion check for each before implementation.
- **Show evidence of the learning outcome.** When Module 1 is implemented,
  consider a short walkthrough showing a question, retrieved records,
  generated answer, and a check of the answer against its sources. Clearly
  label whether the example uses a local or hosted model.
- **Keep the first generative slice focused.** Demonstrate the existing
  retrieval-then-generation flow before adding embeddings, tool-calling agents,
  real-dataset ingestion, or other infrastructure.
