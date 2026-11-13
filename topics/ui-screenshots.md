# Screenshots for UI changes

When a PR changes something that a user can see, post "before" and "after"
screenshots in the PR. This applies when you open a PR, and when a later
commit changes the UI again.

## What counts as a UI change

- Changes to markup, components, templates, CSS, themes, or design tokens.
- Changes to text, labels, icons, images, or layout that a user sees.
- Changes to states that a user sees: empty, load, error, hover, focus,
  disabled, or open.
- Changes to logic that change what the UI shows, even if no UI file changes.

## Steps

1. Take the "before" screenshots from the base branch, not from memory.
   - Use the same page, data, user, viewport, and theme for "before" and
     "after".
2. Take the "after" screenshots from the PR branch.
3. Show each changed state. Include the mobile width when the layout is
   responsive, and the dark mode when the app supports it.
4. Crop each screenshot to the changed area. Add one full-page screenshot
   when the change affects the layout of the page.
5. Post the screenshots in a table with a "Before" column and an "After"
   column. Put a one-line caption on each row.
6. If the change is an animation or an interaction, add a short video or a
   GIF.

## Rules

- When a project skill or a project document tells how to take screenshots
  (for example, `verify-wp-env-change`), use it.
- Remove private data from screenshots: emails, tokens, and real customer data.
- Do not post screenshots that show an old version of the code. Take new
  screenshots after each commit that changes the UI.
- `gh` cannot attach an image to a comment. If you cannot upload the images,
  save them to files and give me the paths. Then I will add them to the PR.
- Do not commit screenshots to the repo unless the repo already does this.
- If you cannot run the app to take a screenshot, tell me. Do not skip this
  step without a report.
