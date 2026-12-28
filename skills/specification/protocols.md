# Writing protocols.md

## Logic

A place to study an algorithm: how several actions reach a goal together,
when they may overlap or fail, between parts or between two requests on one.

It is optional. The project writes one when it finds a problem worth
studying: a goal that no single operation can reach, or that the code can
easily miss, e.g. an invariant under requests at the same moment. Finding
and solving the problem is the project's work.

## Form

```
## <Protocol>

<What it is for.>

Goal:
- <What is to hold, or to happen.>

How:
- <The steps, or the technique, citing the operations, events and calls.>

Breaks:
- <What may go wrong>: <what follows>.
- [<tag>] <The same, for one that a test checks.>
- <What may go wrong>. Accepted: <what happens, and why it is fine>.
```

## Constraints

- `Goal:` is an invariant of `model.md`, what relates two parts, which no
  invariant can say, or what happens in the end. It holds but for what an
  accepted break says.
- `How:` cites what a person or a caller can see, which is in the operations
  and the interfaces: it adds none. How the code reaches the goal, e.g. a
  lock, is stated here, and binds it. Its items are numbered when their
  order matters.
- `Breaks:` holds what the project chose to study. A tag, only there, asks
  for one test, which makes the break happen and checks what follows.
- It is in the domain that may cite all it needs, else at the top level. A
  threat may cite one as a mitigation.

## Advice

What may go wrong, to think with, not a list to go through:

- the state changed since the sender read it;
- a request is lost, or its answer: the sender cannot tell which;
- a request is sent twice, by a person or a library;
- two requests arrive, or are answered, in another order;
- a copy of a request arrives long after the others;
- a part stops halfway, e.g. a tab closed, a server restarted;
- two parts run different versions, e.g. a tab opened before an update;
- two runs read the same state before either writes.
