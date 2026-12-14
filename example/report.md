# Clay Studio · Sample SEO review

One saved homepage, assumed to represent a public production page intended for search. Remove the indexing exclusion first.

| Priority | Evidence in index.html | Impact | Fix and retest |
|---|---|---|---|
| P1 | Line 5 sets robots to noindex | A crawler that sees this directive can exclude the homepage | Remove the tag from production only. Fetch the deployed page and check both HTML and X-Robots-Tag for exclusions. Verify crawl access and use URL Inspection after recrawl. |
| P2 | Lines 2–7 contain no meta description | The site misses a chance to suggest useful snippet text | Add the description below and verify one description in the rendered head. |

Suggested copy for the head, based on the class details on line 9

```html
<meta name="description" content="Throw your first bowl at Clay Studio’s Saturday pottery class. Clay and firing are included.">
```

**Verify** the image on line 10. It lacks an alt attribute. Describe the image if informative or use an empty alt attribute if decorative.

**Passed** the title and H1 both identify weekend pottery classes. The image reserves space with dimensions.

**Unverified** live headers, robots.txt, sitemap, canonical destination, mobile rendering, search index status and field performance.
