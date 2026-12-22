# Design principles

Craft rules for mocking a feature inside an app that already exists. The mockup designer and
the mockup critic both read this file. It holds general craft. The project's own taste lives
in the project, in the files the prompt's `Taste:` line names, and the project wins wherever
the two disagree. The owner's notes win over both.

The rules under "House rules" come from notes the owner gave more than once in past design
sessions. The rest is a floor. None of it picks the direction.

## Start from the app

- Read the taste files and the components the spec names before drawing anything. A feature
  mockup extends a look that exists. It does not propose a new one.
- Mock with the styles, components and icons the app already has, so the mockup can become
  code. Where the app has a control for a job, use that control for the same job.
- Use real content at real lengths: the longest title, the empty list, the three-digit number.
- One family of type is usually right in app UI. Numbers and data go in the plain face, and
  the display face is for display.

## House rules

1. **The main object stays put.** Whatever the user came to the screen for keeps its place
   and its size. Menus and panels cover it. Nothing reflows to make room for them.
2. **One composition at every size.** Shrink the main object before restructuring. A phone
   layout is the same idea rebuilt for a hand, never a second layout with different parts.
3. **The frame is fixed.** Headers sit at the same height in every state and a panel keeps
   its size whatever it holds. Blank space is fine. A control that moves when its content
   changes cannot be pressed twice in a row.
4. **Configuration hides behind openers.** Settings live behind a button, in a drawer on a
   phone. Group the openers in one cluster. Do not flank the main object with them for
   symmetry.
5. **One control per function.** No second button that does what an existing one does, no
   extra close-and-do-something button. Cutting a control is better than adding one.
6. **Feedback sits beside its cause.** What a control changes shows next to that control,
   without a scroll.
7. **The current thing is loudest.** Past, secondary and inactive information is visibly
   quieter than what is happening now.
8. **Few plain words.** Label a control with its action in one or two words. Drop the label
   where the icon is enough. Never name a thing the way the code does.
9. **Height is scarce.** Fight for vertical space, on a phone most of all. The project's
   target size holds unless the owner trades it for height.
10. **Motion is small.** Change the content, not the whole surface. Two states never show
    at once mid-transition. Motion reports a change of state and decorates nothing.
11. **Finish the edges.** Padding inside panels, even gaps, things centred in the space they
    have, scrollbars styled or hidden.
12. **A power gesture needs one hint.** Long press, double tap and the like are welcome when
    the interface shows them once.

## The floor

Check these on the rendered mockup, not in the markup.

- **Contrast.** Body text 4.5:1, large text 3:1. A deliberately quiet element may go under
  that when the owner has chosen it.
- **States.** Default, hover, focus, active, disabled, and for anything that loads or can
  fail: loading, error, empty. An empty state says what to do next.
- **Keyboard and focus.** Every control is reachable and its focus is visible.
- **Phone.** It works at 390px wide with the project's target size.
- **Overflow.** The longest real content does not clip, wrap badly or push a control.
- **Reduced motion.** Anything that moves has a still version.
- **Overlays escape their container.** A menu inside a scrolling or clipped parent is not cut
  off.

## Defaults to refuse

Each of these is what a generated design reaches for when nobody decided. The project's taste
or the owner's note can ask for any of them. Without that, redraw the element.

- Identical cards of icon, heading and text as the structure of a screen. Cards inside cards.
- A big number with a small label and supporting stats.
- A small label above a heading. Tracked-out capitals for labels.
- One word of a heading in italics, bold or colour.
- Section numbers where the content is not a sequence.
- Gradient text. Glass and blur as decoration. A coloured bar down one side of a box.
- A progress ring or sparkline standing in for content.
- A monospace face for labels that are not code or measurement.
- Emoji or unicode glyphs as icons. An arrow appended to a link or button.
- A modal for a task that needs no interruption.
- An entrance animation on every element, or a hover effect on every card.
- Copy that sells or explains the interface. Helper text under a control that is already
  clear.

## The mockup files

- One self-contained HTML file per mockup, opened from disk with no build and no server. Load
  the app's fonts and copy the styles it needs.
- Desktop and phone both show in the one file, each state reachable by using the mockup or
  laid out side by side.
- `<name>.md` beside it: the idea in one line, what it gives up, the states it covers.
- Look at the render before you hand it back, at desktop and phone widths:

      pnpm exec playwright screenshot --viewport-size "1440,900" --full-page file://<absolute path> <png>
      pnpm exec playwright screenshot --viewport-size "390,844" --full-page file://<absolute path> <png>

  Use the project's package runner, one command per call. Write the pictures to a temporary
  directory outside the repository. Fix what one look shows before looking again.
