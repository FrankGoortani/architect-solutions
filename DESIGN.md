---
name: Architect.Solutions
description: Frank Goortani’s essays and The Centaur CTO
colors:
  paper: '#faf8f2'
  ink: '#201f1b'
  muted: '#54534e'
  rule: '#c9c7be'
  accent: '#b42e17'
  paper-dark: '#1b1b19'
  ink-dark: '#f7f4ec'
  muted-dark: '#c7c3ba'
  rule-dark: '#494841'
  accent-dark: '#ff8868'
typography:
  display:
    fontFamily: Source Serif 4, Georgia, serif
    fontSize: clamp(3.15rem, 5.25vw, 5.15rem)
    fontWeight: 510
    lineHeight: 1.01
    letterSpacing: -0.035em
  headline:
    fontFamily: Source Serif 4, Georgia, serif
    fontSize: clamp(2.3rem, 3.35vw, 3.25rem)
    fontWeight: 510
    lineHeight: 1.05
    letterSpacing: -0.035em
  title:
    fontFamily: Source Serif 4, Georgia, serif
    fontSize: clamp(1.7rem, 2.25vw, 2.2rem)
    fontWeight: 510
    lineHeight: 1.16
    letterSpacing: -0.025em
  reading:
    fontFamily: Source Serif 4, Georgia, serif
    fontSize: clamp(1.18rem, 1.5vw, 1.35rem)
    fontWeight: 400
    lineHeight: 1.65
  body:
    fontFamily: Public Sans, sans-serif
    fontSize: 1.0625rem
    fontWeight: 400
    lineHeight: 1.62
  label:
    fontFamily: Public Sans, sans-serif
    fontSize: 1rem
    fontWeight: 550
    lineHeight: 1.4
rounded:
  control: 5px
spacing:
  section: clamp(3rem, 5.3vw, 5.5rem)
  row: 2rem
  action: 1.25rem
components:
  button-primary:
    backgroundColor: '{colors.ink}'
    textColor: '{colors.paper}'
    typography: '{typography.label}'
    rounded: '{rounded.control}'
    padding: 0.95rem 1.4rem
  button-primary-hover:
    backgroundColor: '{colors.accent}'
  book-link:
    textColor: '{colors.ink}'
    typography: '{typography.label}'
  navigation:
    textColor: '{colors.ink}'
  back:
    textColor: '{colors.accent}'
    typography: '{typography.label}'
  entry:
    typography: '{typography.title}'
    textColor: '{colors.ink}'
    padding: 2rem 0
---

# Design System: Architect.Solutions

## Overview

**Creative North Star: "Illustrated folio"**

An arch and a vermilion sun identify the publication. Black engravings give each subject a recognizable silhouette.

Thin rules separate entries. In the essays, a narrower column and generous leading carry the reader through longer arguments.

**Key Characteristics:**
- Engravings on ivory paper
- Serif titles and article text
- Ruled essay lists

## Colors

The accent marks active navigation, focus, list markers and hovered links. The paper, ink, muted text and divider colors switch together with the reader’s theme.

## Typography

Source Serif 4 sets the masthead, headings and long passages. Public Sans carries navigation, summaries, dates and actions. Both families load locally.

**The Reading Rule.** Underline links in bylines and article prose.

## Layout

Shared margins frame a column up to 1296px wide. Essay headings have up to 925px and prose up to 728px. Below 1000px, dates move above titles. At 780px and below, the opening stacks and the menu collapses when scripts are available.

## Elevation & Depth

Flat paper and single-pixel rules separate sections. Illustrations use multiply in light mode. Dark mode reverses the engraving with a hue correction and screen blending.

## Shapes

The arch and sun repeat in the masthead and aqueduct. Primary actions have slightly rounded corners. Thin outlined SVG icons inherit the link color.

## Components

- Primary actions use paper-colored text on ink and shift to the accent on hover. The book link pairs an open book icon with text.
- The current navigation link has a colored underline. Focus draws a 3px outline with a 5px gap.
- Each essay row links through its title. Hover highlights the title and arrow together.
- `aqueduct.webp`, `centaur.webp` and `instruments.webp` are original ImageGen illustrations created for this site. The last file contains three separate essay illustrations.

## Do's and Don'ts

- Do keep keyboard focus visible in both themes.
- Do use tabular numerals for dates in essay lists.
- Don’t put shadows behind the illustrations.
- Don’t animate arrows when readers prefer reduced motion.
