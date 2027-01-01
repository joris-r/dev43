# Dev43

A specification-driven development process for humans and LLM agents,
packaged as a Claude Code plugin. Its documentation starts in
[docs/](docs/README.md), with the process in
[docs/process/](docs/process/README.md) and the form of the
specification in [docs/specification/](docs/specification/README.md);
the released versions are in [CHANGELOG.md](CHANGELOG.md).

## Why Dev43

The hard part of working with AI agents is trusting what they produce.
Dev43 keeps the agent inside a disciplined process: specification first,
then tests, then code.

The specification is made of living documents and comes with traceability
tags (as readable keywords). The test suite is produced before the code
and traces the requirements. Agent skills check soundness and
completeness. Invariants on the data model are checked against the
effects of the operations.

The approach comes from safety-critical software processes, adapted to
agentic development. The internal correctness of the specification is
inspired by the formal B method.

Used in [Gilda](https://github.com/joris-r/gilda), a web service for
association scheduling (Python, Litestar, Datastar and PostgreSQL).

## Install

Needs git, and Python 3.12 or later. Used on Linux; not tested on macOS and
Windows.

From a Claude Code panel in VSCode:

- open the "/" menu
- go to "Manage plugins" (Customize section)
- in the "Marketplaces" tab:
  - paste `joris-r/dev43`
  - click "Add"
- in the "Plugins" tab:
  - dev43 should show up
  - click "Install"
  - choose "Install for you" (or any other option)
  - "dev43@dev43" should appear with a green dot

### From Dev43 4

A project on 4.17 migrates to 5 by itself: the agent proposes it at the
start of its next session.

A project on an earlier version goes through 4.17 first:

1. in the "Marketplaces" tab, remove `dev43`, which also uninstalls the
   plugin, then add `joris-r/dev43#v4.17.0` and install the plugin again
2. in the project, let the agent migrate to 4.17
3. remove `dev43` again, add `joris-r/dev43` and install the plugin: the
   agent migrates to 5

## Usage

In a new or existing project, run:

```
/dev43:init
```

This creates and commits:

- `CLAUDE.md`, telling the agent to use Dev43 (add your own directives below)
- `docs/`, for the specification
- `docs_future/BACKLOG.md`, for future work

To put these two folders elsewhere, e.g. under `DOCS/`, `init`
writes `.dev43.toml` at the project root:

```toml
specification = "DOCS/current"
future = "DOCS/future"
```

Git is mandatory, the agent will init the repository if absent.

The agent records where the process stands in trailers at the end of
each commit message. So never clear the agent's context while work is
uncommitted. Tests and Implementation each run in a sub-agent with a
fresh context; the agent relays its messages and your replies word for
word.

You review the specification and try the software; agents check the
tests and the code.

The first increment sets up the stack with a trivial feature, such as a
health check or "hello world". On existing code, it describes the existing
stack instead.

Then you are in Pause: ask for something and the agent starts
an increment, which can go through these four **phases**:

1. **Planning**
2. **Specification**
3. (writing of) **Tests**
4. **Implementation**

Work in each phase happens in these three **steps**:

1. **Exploration**: you discuss with the agent.
2. **Production**: the agent does the work in one go.
3. **Review**: you review the specification, agents review the
   tests and the code. A mark asks you to rule on a choice; the word
   `marks` goes through them.

You won't always go through all the phases and steps, only those needed by
the complexity of the increment. The phases and gates of the increment are
decided during planning.

A large change can be first written ahead, in `docs_future/<feature>/`, with
the outline of the increments that carry it out and one git patch of
`docs/` per increment: `/dev43:open <feature> <n>` applies it to `docs/`
for reading or editing, `/dev43:save` stores it back, `/dev43:close`
discards the edits. Once you have approved it, `dev43:supervise` can run
those increments without you: it relays only the decisions that need you.

## Examples

[docs/examples/](docs/examples/) holds five example specifications:

- [01_todo_cli](docs/examples/01_todo_cli/docs/README.md): a CLI, with
  a feature written ahead in `docs_future/tags/`
- [02_kanban_web](docs/examples/02_kanban_web/docs/README.md): a web
  app, with a page design
- [03_room_booking](docs/examples/03_room_booking/docs/README.md): a
  web app in three domains, with an API, a command line, a nightly
  job and an email
- [04_shipping](docs/examples/04_shipping/docs/README.md): a price
  and delivery quote, with an API and no stored state
- [05_canteen](docs/examples/05_canteen/docs/README.md): three services,
  each with its own database, and the protocol that settles an order

See [Gilda](https://github.com/joris-r/gilda) for a bigger project.

## License

MIT, see [LICENSE](LICENSE).
