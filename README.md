# Hamza Bin Maqsood · AI Engineer & Full-Stack Developer

[View the portfolio](https://hamzabinmaqsood.github.io/Hamza-Bin-Maqsood-Portfolio/)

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

Open http://localhost:8000/. The builder updates marked groups and text slots in `index.html`. Keep the markers in place when changing the layout. The browser uses the generated markup directly. To regenerate the social card, render `tools/social-card.svg` at 1200 × 630 with Inter and Liberation Serif installed, then export to `assets/images/portfolio-card.jpg`.

Before publishing, check project and credential filters, keyboard focus, the mobile menu, case study links, both color themes and the six sample controls.
