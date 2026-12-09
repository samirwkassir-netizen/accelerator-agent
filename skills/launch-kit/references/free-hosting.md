# Putting one HTML page online for free: dated snapshot

**Last checked: 2026-12-01; GitHub Pages rows checked again 2026-12-10.** Fallback only. Menu names and free limits change. The scout opens these docs again at run time and corrects any step that has moved. Ids point to `sources.json` in this folder.

The landing page is one file, `landing/index.html`. Any of these three will host it. Always offer the founder the choice, GitHub Pages included, with its warning. Write the steps into the kit for the one the founder picks, in the founder's words, with the date you checked them.

## Which one to suggest

| | Free limits that matter for one page | Good to know | Sources |
|---|---|---|---|
| **Cloudflare Pages** (first choice) | Requests to static files are "free and unlimited". 100 custom domains per project. Drag and drop takes up to 1,000 files of up to 25 MiB each. | A project made by drag and drop cannot be switched to Git later. Cloudflare's docs now also point new static sites to Workers static assets, so the menu wording may shift. | [H1, modified 2026-11-30] [H2, 2026-11-28] [H3, 2026-09-08] [H13, 2026-11-30] |
| **Netlify** (second choice, best if you want a form with no code) | USD 0 plan with 300 credits a month. One live deploy costs 15 credits, bandwidth 20 credits per GB, and form submissions are free. | The limit is hard. When credits run out the site is paused and visitors see "Site not available" until the next month or an upgrade. Twenty updates in a month would use the whole allowance. | [H4, updated 2026-10-27] [H5, read 2026-12-01] [H6, read 2026-12-01] |
| **GitHub Pages** (free, and the agent can set it up with `gh` if you say yes) | Site up to 1 GB, soft limit of 100 GB of traffic a month. With GitHub Free the repository must be public. | GitHub's terms, effective 2026-08-27 and read again on 2026-12-10, say Pages "is not intended for or allowed to be used as a free web hosting service to run your online business", nor for a site "primarily directed at either facilitating commercial transactions". A page that takes orders or payments is out. A page that only describes a business is a grey area. Tell the founder this plainly and let them choose. | [H7, read 2026-12-10] [H8, read 2026-12-10] [GH1, effective 2026-08-27] |

## Cloudflare Pages, drag and drop

Checked against [H1] on 2026-12-01.

1. Make a free Cloudflare account and open the dashboard.
2. Open **Workers & Pages**.
3. Select **Create application**, then **Get started**, then **Drag and drop your files**.
4. Type a project name.
5. Drag the `landing` folder (the one holding `index.html`) into the box.
6. Select **Deploy site**. Cloudflare shows the page's free address when the upload finishes.
7. To update the page later, open the project and upload the changed folder as a new deployment. Read the exact button name on the docs page, since it was not checked on 2026-12-01.

To see how many people visit: open the project, go to **Metrics**, and select **Enable** under Web Analytics. Cloudflare adds the counter on the next upload. It is free and does not use cookies. [H11, modified 2026-04-17] [H12, read 2026-12-01]

## Netlify Drop

Checked against [H4] on 2026-12-01.

1. Make a free Netlify account and stay logged in. Netlify recommends this so the site lands in your account.
2. Go to `https://app.netlify.com/drop`.
3. Drag the `landing` folder onto the page. If it is zipped, unzip it first.
4. The page goes live at an address Netlify shows you.
5. To update, open the site, go to **Deploys**, and drag the folder onto the box at the bottom of that page.

**If the page has a form** and the founder has no other place to collect replies, Netlify can catch them with no code. Checked against [H9, updated 2026-09-16] and [H10, updated 2025-07-14]:

1. The `<form>` tag needs `name="contact" method="POST" data-netlify="true"`.
2. Add `netlify-honeypot="bot-field"` to the form and a hidden field named `bot-field`. Real people never see it. Robots fill it in and are dropped.
3. In Netlify open **Forms** and select **Enable form detection**, then upload the folder once more. Detection starts with the next deploy.
4. Netlify then collects the replies for you in its dashboard.

The template's form block already carries these attributes behind a comment. Switch them on only if the founder hosts on Netlify.

## GitHub Pages

Checked against [H7] and [GH1] on 2026-12-10. Read the warning in the table first. Two ways: by hand, or the agent does it with the GitHub command line tool.

**By hand**

1. Make a free GitHub account.
2. Select the **+** at the top right, then **New repository**.
3. Name it `your-username.github.io`, all lower case. With GitHub Free it must be public. Switch **Add README** on. Select **Create repository**.
4. Add `index.html` to the repository. GitHub Pages uses it as the entry file.
5. Open **Settings**, then **Pages** in the side menu ("Code, planning, and automation" section), and choose the branch to publish from.
6. Select **Visit site**. A change can take up to 10 minutes to show.

**The agent does it, only after the founder says yes**

Ask first, in these words: "I can create a public GitHub repository called <name> under your account, put the page in it and switch on GitHub Pages. It will be public. Shall I?" Run nothing before a clear yes. The founder logs in to `gh` themselves (`gh auth login`); the agent never asks for a password or token.

1. In the `landing` folder: `git init`, `git add index.html`, `git commit -m "Landing page"`, and make sure the branch is called `main`.
2. `gh repo create <name> --public --source=. --push` creates the repository and pushes the page [GH3, read 2026-12-10].
3. `gh api -X POST repos/<owner>/<name>/pages -f "source[branch]=main" -f "source[path]=/"` switches Pages on. The endpoint is `POST /repos/{owner}/{repo}/pages`, and `source.path` may be `/` or `/docs` [GH2, read 2026-12-10].
4. Give the founder the address shown under **Settings**, then **Pages**, and wait up to 10 minutes.

## A custom domain

All three accept a domain the founder already owns. A domain is the one part that costs money, and prices differ by ending and by seller. The scout finds the current price from a registrar that sells to the founder's country and dates it. If the founder has not budgeted for a domain, the free address is fine for launch.

## After it is online

1. Open the address on a phone, not only on the laptop.
2. Press the one button. Make sure it reaches the founder: a WhatsApp chat, an email, or a form reply.
3. Put the address in the Instagram and TikTok bios.
