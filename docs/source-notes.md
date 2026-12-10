## Feature page structure

Checked on: Approvals Work Area with Enhanced User Interface and Adaptive Search (f31180)

- Sections vary per feature. "On This Page" (right panel) lists which ones exist.
  f31180 has Steps to Enable, Tips And Considerations, Key Resources; no Access Requirements.
- Section names are inconsistent in case ("Tips And" vs "Tips and"); match case-insensitively
- Description contains bold subheadings (e.g. "Approvals Tasks", "Quick View") and
  image captions that are NOT sections. Only the HTML tags tell them apart.
- Steps to Enable is a numbered list, so order is given
- Step types seen: prerequisite (patching), scheduled process, profile option, opt-in, security
- Codes follow "Name (CODE)", e.g. Approval Requests UI Enabled (ORA_FND_APPROVALS)
  - _PRIV = privilege, _DUTY = duty role, other = likely profile option
- Profile options can belong to other modules (FND = Applications Core) and use
  different setup tasks (Manage Applications Core Administrator Profile Values)
- Limitations can appear as prose in Tips, not only as a "Features not supported" list
- Key Resources: links, sometimes with notes like "(available January 5)"
- Images inside the description: strip

- Feature title tag/class: TODO (DevTools)
- Section heading tag: TODO (DevTools)
- Bold subheading tag: TODO (DevTools)