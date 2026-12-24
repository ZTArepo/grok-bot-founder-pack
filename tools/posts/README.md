# posts: finished social images from a brand file and a content file

The bot writes the words. `render.py` lays them out in Chromium and saves PNGs. It needs Python 3 and Chromium or Chrome, and nothing to install with pip.

```
python3 tools/posts/render.py check                 # is Chromium there? if not, what to install
python3 tools/posts/render.py my/content.json       # every post, into a new folder next to it, plus sheet.png
python3 tools/posts/render.py sheet my/content-posts  # one contact sheet of a folder
python3 tools/posts/render.py                       # render the examples (a quick test)
```

Set `CHROME=/path/to/chrome` if Chromium is somewhere unusual. Each run writes a new folder (`content-posts`, `content-posts-2`, ...) and never replaces a file.

## brand.json

| field | |
|---|---|
| `name` | required |
| `colours` | required, one or two hex colours, main colour first. Contrast is checked and fixed: a colour that is not readable is never used for text |
| `phone`, `website`, `handle` | optional, printed in the footer only if given |
| `logo` | a PNG, JPG, WebP or SVG next to the brand file, or `null` |
| `type` | `sturdy` (wide grotesque), `slab` or `classic` (serif) |
| `language` | `en`, `fr` or `es`, for the small labels ("Offer", "Offre", "Oferta") |

## content.json

`{"brand": "brand.json", "posts": [ ... ]}`. Every post has `kind` and `format`. `format` is one of `square` 1080x1080, `portrait` 1080x1350, `story` 1080x1920, `landscape` 1200x628, or a list of them. A tip in `carousel` format becomes a cover, one slide per point and a last slide.

| kind | required | optional |
|---|---|---|
| `tip` | `title`, `points` (text, or `{"head", "text"}`) | `end`, `photo` |
| `offer` | `headline` | `detail`, `price`, `until`, `photo` |
| `before_after` | `headline`, `before`, `after` | `detail` |
| `review` | `quote`, `who` | `stars` (1 to 5), `source` |
| `hiring` | `role`, `apply` | `headline`, `points` |
| `hours` | `hours` (`[["Mon - Fri", "8am - 6pm"], ...]`, up to 8 rows) | `headline`, `note` |
| `event` | `headline`, `when` | `where`, `detail`, `photo` |
| `number` | `number`, `caption` | `note` |
| `team` | `name`, `role` | `text`, `photo` |
| `faq` | `question`, `answer` | |
| `photo` | `photo` | `headline` (a few words) |

Any post can also take `label` (the small tag at the top), `file` (output name), `turn` (0, 90, 180, 270 degrees) and `focus` for its photo (`top`, `bottom`, `left`, `right`, `center` or `"x,y"` from 0 to 1).

## What it does for you, and what it refuses

- `photo` fills the frame with a good picture and adds only a small plate with the name and contact. Use it when the photo is the point.
- Drawings: an SVG in `photo` is used as it is. Draw it about 1080 by 700 with no background, flat, in the brand colours, filling the frame. All of it is shown.
- Photos: turned upright from the phone's rotation tag, brightened when dark (before and after photos get the same correction), and cropped to keep a face in view. Text never sits on a photo.
- Text that does not fit shrinks to a readable minimum. If it still does not fit, that image is not made and the error names the field and its length.
- A missing or unknown field, a bad format or a missing photo is a plain error that names it. Nothing is invented: no phone, price, review, star rating or claim that is not in the files.

## Example photos

`examples/boulangerie/pains.jpg` is "Artisan Loaves of Bread" by Drew Coffman (CC0, via Wikimedia Commons), darkened and stored sideways on purpose to test the fixes. `examples/boulangerie/tartines.jpg` is "0727jfToasted_breadfvf.jpg" by Judgefloro (public domain, Wikimedia Commons). Fonts are under the SIL Open Font Licence, files in `fonts/`.
