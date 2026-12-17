# Hamza Bin Maqsood · AI Engineer & Full-Stack Developer

[View the portfolio](https://hamzabinmaqsood.github.io/)

A static site built with HTML, CSS, JavaScript and a small Python publishing step. It runs on GitHub Pages. All portfolio content, links and case studies are readable without JavaScript.

## Edit the content

Edit the files in `content/` directly or through Pages CMS. The GitHub Actions workflow builds the HTML on each push to `main`. The CMS field definitions live in `.pages.yml` with a matching `pages.yml` for compatibility.

| File | Content |
| --- | --- |
| `site.json` | Headline, about, contact and social metadata |
| `projects.json` | Case studies, source repositories, demos, screenshots and videos |
| `experience.json` | Roles, dates, contributions, technologies and optional evidence |
| `skills.json` | Technology groups |
| `certificates.json` | Thumbnails, documents and verification links |

Set `visible` to false to hide an entry and `order` to control its position. Files in a public repository remain public even when the site hides an entry.

### Organizing projects

Use `category` to group work by SyntecX, Freelance, Personal or Volunteer. Use `discipline` for AI engineering, Backend or Full-stack. Choose a cover style, then add entries in `gallery` with an image path and a descriptive caption. The mobile style presents three screens together. Most other styles use the first image as the cover. The editorial, volunteer and author covers have dedicated layouts.

Set `access` to true for a client or employer portal. A portal link opens separately so the case study is still available. Use only public repositories for source links. Review all media for visible account information, private documents and contact details before committing.

### Project pages

The publishing step generates a shareable page under `projects/<slug>/` for each visible project and refreshes the sitemap. Keep existing slugs stable when you rename a project. Use a unique lowercase slug containing only letters, numbers and hyphens. Run the build before previewing a fresh checkout. The deployment workflow runs the same build and publishes all generated pages.

Each card opens the detail page. The gallery uses the order and captions in `gallery`. Add at least two public images to enable swiping and next / previous controls. Label diagrams and sample data clearly. Full-size links and scrolling still work with JavaScript disabled.

### Search and URL changes

The public site is [hamzabinmaqsood.github.io](https://hamzabinmaqsood.github.io/). The build uses the site root in `tools/build_snapshot.py` for canonical URLs, preview images, structured data, [robots.txt](https://hamzabinmaqsood.github.io/robots.txt) and [sitemap.xml](https://hamzabinmaqsood.github.io/sitemap.xml). Submit the sitemap URL under the root property in Google Search Console.

The sitemap lists the homepage and visible projects. Links under the previous portfolio folder redirect to the corresponding new pages. Keep the verification tag in `index.html` when editing the template. Each project can supply an optional `seoTitle` and `seoDescription`. The title and overview are the defaults.

### Project walkthroughs

The six examples in `tools/examples/` use sample data. No records are sent to an API. Set the optional `example` key to a matching file stem to use one. Leave it blank for an ordinary project.

To add a recorded walkthrough, add a browser-compatible MP4 file under `assets/videos/` and set the corresponding project's `video` field, for example `assets/videos/documind.mp4`. An HTTPS URL to a playable video file also works. The player appears inside the case study. Use a clean example environment with synthetic data. Keep private uploads, credentials and webhook URLs out of recordings. A separate `live` field accepts an HTTPS link to a public demo.

## Preview and verify

From the repository root, run the following with Python 3.12 and Node.js installed.

```sh
python tools/build_snapshot.py
python tools/check_site.py
node --check assets/js/main.js
node --check assets/js/certifications.js
python -m http.server 8000
```

Open http://localhost:8000/. [Preview the responsive layout](https://hamzabinmaqsood.github.io/tools/preview.html) or visit the same path on the local server. The builder updates marked groups and text slots in `index.html`. Keep the markers in place when changing the layout. The browser uses the generated markup directly. To regenerate the social card, render `tools/social-card.svg` at 1200 × 630 with Inter and Liberation Serif installed, then export to `assets/images/portfolio-card.jpg`.

Before publishing, check project and credential filters, keyboard focus, the mobile menu, project routes, gallery controls, both color themes and the six sample controls.

The site serves local Latin subsets of Manrope and Fraunces. Their SIL Open Font Licenses are in `assets/fonts/`.
