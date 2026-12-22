# Critique rubric

How the mockup critic judges a mockup and what it hands back. Read
`design-principles.md`, beside this file, first. The rules it names are the ones a finding
cites.

## What you judge from

Screenshots at desktop and phone widths, taken with the commands in design-principles.md, and
the HTML for the details a picture does not show. A finding about the render needs a picture
you looked at.

## Ask, in this order

Stop adding findings once you have five. An earlier question outranks a later one.

1. **Does it do what the spec says?** A spec row the mockup contradicts or leaves out.
2. **Is the main object still the main object?** Something louder than it, something that
   moves or shrinks it, chrome that has grown.
3. **Can the user do the task without thinking?** A control whose result is not obvious, two
   controls for one function, feedback far from its cause, a step that could go.
4. **Does it belong in this app?** A control, colour, face or spacing the app does not use, or
   a job the app already has a control for.
5. **Does it hold at the edges?** The floor in design-principles.md: states, overflow, phone,
   focus, contrast.
6. **Did nobody decide something?** An item from "Defaults to refuse".

## What a finding is

    ### C<n>: <the problem in a few words>
    Where: <the element, and the picture or the HTML line>
    Rule: <the house rule, floor item, spec row or taste line it breaks>
    Why here: <what it costs this feature's user, in one or two sentences>
    Change: <one concrete change. Prefer removing, regrouping or fixing a position>

Rank by what it costs the user, worst first. Number from C1 in every critique. At most five
in mode critique. In mode polish, as many as the floor and the edges need, and each one a
change that leaves the idea alone.

## What you do not write

- **A score.** There is no number to raise.
- **Anything the design log lists under Settled or Declined.** The owner chose it. If a
  settled choice breaks the spec, say so once, as a question, under `## For the owner`.
- **A finding whose fix adds a control, a hint or an adaptive variant for an edge case,**
  unless the edge case loses the user's work. Past critiques that added things were undone.
- **A heuristic enforced over a choice the owner made for feel.** Target size, empty space
  and consistency are floors the owner may trade away, and the design log says when they did.
- **Praise, a summary of the mockup, or a list of what works.** One line under
  `## Keep` is allowed when a later change is likely to break something good.

## The file

`<mockups dir>/critique.md`, rewritten every time:

    # Critique: <mockup file>
    Mode: <critique | polish>
    Findings: <n>

    ## Findings
    ### C1: ...
    ## Keep
    ## For the owner
