# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Zola static site generator** project for rrwright.com. Zola is a fast static site generator written in Rust.

## Build Commands

```bash
# Build the site (output to public/)
zola build

# Run local development server (http://127.0.0.1:1111)
zola serve

# Validate site structure
zola check
```

## Technology Stack

- **Zola 0.23.6** - Static site generator (install via `brew install zola`); CI pins the same version in `.github/workflows/deploy.yml`
- **Tera 2** - Template engine (Zola 0.23+). No macros or `slice` filter; use components and `[start:end]` slicing
- **SCSS** - Stylesheets (auto-compiled via `compile_sass = true`)
- **Elasticlunr.js** - Client-side search (index generated at build time)

## Directory Structure

- `content/` - Markdown content files
- `templates/` - Tera templates
- `sass/` - SCSS stylesheets
- `static/` - Static assets (images, JS, etc.)
- `themes/` - Zola themes
- `public/` - Built output (generated)

## Configuration

Main config is `config.toml`. Key settings:
- Syntax highlighting uses `github-light` / `github-dark` themes (`[markdown.highlighting]`)
- Sass compilation is enabled
- Atom feed generation is enabled (`atom.xml`)

## Curiosities

Standalone HTML pages live in `content/curiosities/` and are listed automatically by `templates/curiosities.html`, which reads each page's `<title>`, its `<meta name="description" content="...">` and a `<name>.preview.jpg` beside it. `scripts/curiosity_previews.py` captures missing previews with Playwright and the installed Chrome. The pre-commit hook in `.githooks/` runs it for any page being committed without a preview and adds the image to the commit; enable it once per clone with `git config core.hooksPath .githooks`. Old root URLs of the pages redirect via stubs in `static/`.

## Deployment

GitHub Actions workflow in `.github/workflows/deploy.yml` handles deployment.
