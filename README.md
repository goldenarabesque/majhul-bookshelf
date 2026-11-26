# majhul bookshelf

![A book comes off the shelf, shows its black spine with a red edge, turns over and goes back](demo/demo.gif)

A 3D bookshelf in plain CSS and JavaScript. No dependency, no build step.

The covers face you. Pick a book and it comes off the shelf and turns, showing a black spine with a red edge; the summary opens beside it. Turn it over and its back is painted in the cover's own colour.

**[Try the demo](https://goldenarabesque.github.io/majhul-bookshelf/)** — made for [majhul.xyz](https://majhul.xyz).

## Use it

Nothing to install: load the two files from jsDelivr,

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/goldenarabesque/majhul-bookshelf@v1.0.0/src/bookshelf.css">
<script src="https://cdn.jsdelivr.net/gh/goldenarabesque/majhul-bookshelf@v1.0.0/src/bookshelf.js"></script>
```

or copy `src/bookshelf.css` and `src/bookshelf.js` into your project. Then:

```html
<div id="shelf"></div>
<script>
  Bookshelf.mount(document.getElementById('shelf'), {
    shelves: [{ id: 'novels', label: 'Novels' }],
    books: [{
      id: 'crime', shelf: 'novels',
      title: 'Crime and Punishment', author: 'Fyodor Dostoevsky',
      year: '1866', pages: 671, cover: 'covers/crime.webp',
      summary: 'A poor student talks himself into a murder he believes is justified…'
    }]
  });
</script>
```

### A book

| field | | |
|---|---|---|
| `id` | required | unique |
| `title`, `author`, `year` | | shown on the card; title and author also name the button for screen readers |
| `cover` | required | any image, 2:3 works best |
| `shelf` | | the `id` of the shelf it sits on |
| `pages` | | sets the thickness of the book |
| `summary` | | only shown once the book is picked |
| `color` | | colour of the back; without it, the average colour of the cover is used |

### Options

- `shelves`: `[{ id, label }]`, in order. Without it, every book sits on one shelf.
- `labels`: change the words, e.g. in French:
  `{ close: 'Fermer', turn: 'Retourner', turnBack: 'Face avant', pages: 'pages', books: 'livres', book: 'livre' }`
- `onOpen(book)`, `onClose(book)`: callbacks.

The returned object has `open(id)`, `close()` and `turn()`.

### Look

Every colour and size is a CSS variable on `.bs`: `--bs-w`, `--bs-h` (cover size), `--bs-accent` (spine edge, focus, shelf light), `--bs-ink`, `--bs-muted`, `--bs-plank`, `--bs-paper`, `--bs-spine`, `--bs-card`.

## Details

- Real buttons: Tab to reach a book, Enter to pick it, arrow keys to move along a shelf, Esc to put it back.
- On phones the books get smaller, each shelf scrolls sideways and the card becomes a sheet at the bottom.
- Respects `prefers-reduced-motion`.
- Works in current Chrome, Edge, Firefox and Safari (iOS included).

## Demo covers

The covers in `demo/covers` were drawn for this project by `tools/make_covers.py` (fonts under the SIL Open Font License); every title is in the public domain. Use your own covers for your books.

## Licence

MIT © 2026 majhul
