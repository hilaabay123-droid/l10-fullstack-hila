# Round trip: phone to chef and back

```mermaid
sequenceDiagram
    actor Phone as Phone (browser)
    participant Site as Site: agent-card-hila (Cloudflare)
    participant Worker as Worker: chef-kitchen (Cloudflare)

    Phone->>Site: Open the page
    Site-->>Phone: index.html (page, styles and script)
    Note over Phone: Tap "יש בזה אגוזים?" next to dish N
    Phone->>Worker: fetch GET /?dish=N
    Note over Worker: Look up dish N
    Worker-->>Phone: JSON with dish, nuts and answer
    Note over Phone: Show the chef's answer next to the dish
```

The site delivers the page. After that, the page's script runs on the phone and calls the
Worker directly, so the answer does not pass back through the site. The Worker's
`Access-Control-Allow-Origin: *` header is what lets the browser read a reply from another address.
