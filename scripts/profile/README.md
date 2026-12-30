# Profile page source

The images on the profile are made from the page in `src/`, built with React, Tailwind CSS, shadcn/ui and React Flow.
Still pieces are exported as WebP. Moving pieces are exported as animated SVG files, which GitHub can play. People who ask their device for less motion see a still version.

The page itself is black and white, with a ribbon made of the seven products' colours (`src/ribbon.tsx`). Each product keeps the colours, headline font and logo of its own website (`src/themes.tsx`), in its card and in its architecture diagram.

To change the profile, edit `src/hero.tsx` (opening), `src/work.tsx` (products), `src/call.tsx` (the Call IQ sample call), `src/flows.tsx` (architecture diagrams) or `src/main.tsx` (experience, skills and the rest), then run:

```sh
npm install
npm run profile   # rebuilds ../../assets and ../../README.md
```

`npm run profile` needs Playwright's Chromium: `npx playwright install chromium`.
The text version of the CV at the bottom of the profile comes from `../cv_text.md`.

Components in `src/components/ui` are from [shadcn/ui](https://github.com/shadcn-ui/ui) (MIT licence).
