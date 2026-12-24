# Profile page source

The images on the profile are screenshots of the page in `src/`, built with React, Tailwind CSS, shadcn/ui, React Flow and Recharts.

To change the profile, edit `src/main.tsx` (text, projects, skills) or `src/flows.tsx` (architecture diagrams), then run:

```sh
npm install
npm run landscapes   # first time only, needs Python with Pillow
npm run profile      # rebuilds ../../assets and ../../README.md
```

`npm run profile` needs Playwright's Chromium: `npx playwright install chromium`.
The text version of the CV at the bottom of the profile comes from `../cv_text.md`.

Components in `src/components/ui` are from [shadcn/ui](https://github.com/shadcn-ui/ui) (MIT licence).
