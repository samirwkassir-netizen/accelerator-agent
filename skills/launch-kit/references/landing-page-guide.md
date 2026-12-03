# Landing page guide

How to turn `assets/landing-template.html` into a page that belongs to one idea. The template gives the structure and the safety rails. The look and the words are yours to make, every time.

Last reviewed: 2026-12-02. This file is the plugin's own method for its own template, so it holds no outside facts that go stale. Hosting steps, prices and platform rules are never taken from here: they come from the scout's note, with `free-hosting.md` as the dated fallback.

## Words first

Write the copy before you touch a colour. Take it from `03-positioning`, not from your head.

| Part | What it must do | Test |
|---|---|---|
| Promise (the `h1`) | Say what the customer gets, in one line, in words they would use. | Could a stranger repeat it after reading once? Does it name a thing they get, not a feeling? |
| Who it is for | One line above the promise, then three lines the right customer nods at. | Would the wrong customer know to leave? |
| How it works | Three steps: what they do, what you do, what they end up with. | Is there a number or a time in each step? |
| Offer | Price and terms, if a price was set in an earlier stage. | Is anything hidden that will annoy them later? |
| Proof | Only what the founder can show today. | For each line: where is the evidence, and can a visitor check it? |
| Call to action | One action, named plainly, with what happens next. | Is it the same in every place it appears? |

**Words to keep out:** slogans, pull quotes, "we are passionate about", "solutions", "world-class", and anything on the banned list in the build rules. Write the way the founder would explain it to a neighbour.

**Language:** write in the language the customers read. If that is Arabic, Hebrew, Farsi or Urdu, set `lang` and `dir="rtl"` on the `<html>` tag and check the layout mirrors. If the market reads two languages, pick one for the page and say in the kit that a second page can follow.

## Proof: the hard rule

Never write, draw or imply:

- a testimonial or review, even a "sample" one,
- a customer name or logo, or a row of grey logos,
- "as seen in", "trusted by", "join 1,000+",
- a star rating, a count of users, a percentage, a "results" figure,

unless the founder has given you the real thing and where it comes from. If the business has not started, the proof section says so in one honest line and then offers what a visitor can check: the founder's own past work, a free trial or sample, a public account, a guarantee the founder is truly willing to honour. If there is nothing, delete the section. A short honest page beats a long padded one.

## The look: choose it from the idea

The same template in the same colours for every founder would make the kit worthless. Before writing CSS, write three lines in the kit's notes:

1. **Where does this business live?** A kitchen, a workshop, a clinic, a phone screen, a field. Take the palette from that place: two or three colours you would really see there, plus one paper colour and one ink colour.
2. **How should it sound?** Careful, cheerful, blunt, calm. That picks the type.
3. **What is the one picture?** The single object or scene that says what this is. That becomes the hero drawing.

Then change all of these. If any is still the template default, you are not done.

| Lever | How to change it |
|---|---|
| Palette | Set `--paper`, `--paper-2`, `--ink`, `--ink-soft`, `--accent`, `--accent-ink`, `--line`. Check ink on paper and accent-ink on accent reach a contrast of 4.5 to 1. One accent only. |
| Type | Set `--display` and `--body` to system font stacks. No web fonts: they are an outside request. Choices: a book serif (`"Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif`), a clean sans (`system-ui, ...`), a rounded sans (`ui-rounded, "SF Pro Rounded", "Arial Rounded MT Bold", system-ui, sans-serif`), a typewriter (`ui-monospace, "SF Mono", Menlo, Consolas, monospace`). For Arabic add a system Arabic face first, for example `"Geeza Pro", "Noto Naskh Arabic", "Segoe UI", Tahoma`. |
| Hero layout | The default is words left, picture right. Other honest options: picture on top and words below on a full-width colour band, or words only, very large, with a small drawing beside the button. Pick the one that suits how much the picture says. |
| Hero picture | Draw an inline SVG of the one picture from line 3, using the palette, with flat shapes. Or use a real photo the founder owns, saved next to `index.html` and under about 200 KB. Never a stock photo of "customers". Never a generated face. |
| Shape language | `--radius` and the hairlines. Sharp corners and thin rules feel exact. Soft corners feel friendly. Do not use pill-shaped tags or chips. |
| Section order | Keep promise first and call to action last. Between them, put what this customer asks first. For an expensive service that may be proof. For a new product it may be how it works. |
| Sections | Delete any section with nothing true in it. Add one only if the positioning calls for it (for example, "what it is not"). |

Do not add: carousels, pop-ups, cookie banners (the page sets no cookies), chat widgets, countdown timers, fake scarcity, autoplay video, or animations that move text.

## One call to action

Pick the action the founder can really handle today:

| The founder | Use |
|---|---|
| Talks to customers on WhatsApp | A `https://wa.me/<number>` link with a pre-filled first message |
| Wants email replies | A `mailto:` link with a subject line |
| Takes bookings | The founder's booking link |
| Is collecting a waiting list | The form variant in the template, with the founder's form endpoint |

Every element with `data-cta` must point to the same place. The footer may repeat the contact details in plain text. That is not a second call to action.

## Checks before you show the founder

Run the kit checker (it tests most of this), then look at the page yourself.

**Mobile and speed**

- Reads well at 390 px wide with no sideways scroll.
- Buttons and form fields are at least 48 px tall.
- The whole file is small: aim for under 100 KB before any photo.
- No outside requests at all, apart from the form endpoint if there is a form.

**Accessibility**

- `<html lang>` is set to the page's language.
- One `h1`. Headings go in order.
- Every picture has a text description, or `aria-hidden="true"` if it is decoration.
- Every form field has a `<label>`.
- You can reach and use everything with the Tab key, and you can see where you are.
- Text contrast is at least 4.5 to 1. Do not rely on colour alone to carry meaning.
- Motion is small and switches off under `prefers-reduced-motion`.

**Look at it**

If a browser or screenshot tool is available in this session, open the file at 1440 px and at 390 px wide and look. Ask: would I know what this business does in five seconds? Does it look like it was made for this business? Fix what you see. If no such tool is available, say so, and ask the founder to open the file on their phone and laptop before the gate.
