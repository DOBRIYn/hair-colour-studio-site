# Studio Ansatz: a site for a hair colour studio

A concept site by [Daniel Pohorilyi](https://danielpohorilyi.com). The company, its prices and its availability are fictional.

![Studio Ansatz: hair after twelve weeks, the booking page, the phone version](docs/screens.jpg)

**Open the site:** [studio-ansatz.vercel.app](https://studio-ansatz.vercel.app) (in German)

## What it does

- **Shows how a colour grows out.** Drag the weeks from 0 to 16 and watch the roots appear, for full colour and for balayage.
- **Try your own colour.** Choose the hair you have, the one you want and a cool, neutral or warm tone.
- **What a year costs.** Full colour, highlights and balayage side by side with every visit and the total.
- **Booking** by length, thickness and technique, with free times that fit the duration.
- **It says no when it should.** Risky combinations, such as lightening over old dye, lead to a consultation instead of a booking.
- **Owner's view** and **German and Russian.**

## How it's built

Plain HTML, CSS and JavaScript with a WebGL2 shader. No framework, no build step.

- **Four rendered hair colours.** 90,000 strands are rendered in Blender in four natural shades. Everything in between is mixed from them, so blonde stays blonde and doesn't turn into brightened brown.
- **A map for every strand.** An extra render stores the distance from the root and a random value per strand. The shader uses it to draw the regrowth, the highlights and the haircut length.
- **No WebGL?** Ready-made pictures take over.

## Run it

There is nothing to install or build. Open `index.html` in a browser, or serve the folder:

```bash
npx serve .
node test.js    # checks the calculations
```

Useful addresses: `?demo=1` opens the owner's view with a sample request, `?heute=2027-05-01` pretends it is another day.

## Files

| File | What is in it |
|---|---|
| `daten.js` | texts, prices, options |
| `rechnen.js` | calculations and availability, also runs in Node |
| `seiten.js` | pages and forms |
| `szene.js` | the main scene |
| `stil.css` | styles |
| `gemeinsam/` | small shared kit: router, dates, formatting, dialogs, fonts |
| `blender/` | Python scripts that build and render the scenes |
| `test.js` | tests for `rechnen.js` |

File names and comments are mostly German, like the site.

## Good to know

- Nothing is sent or stored on a server. The last step shows what the business would receive.
- Free dates are generated from a seed, so they stay the same between visits.
- Works with a keyboard, on phones from 320 px, and with reduced motion switched on.
- The fonts come from Google Fonts under the [SIL Open Font License](https://openfontlicense.org).
