# Domain & Subdomain Setup Guide

This guide explains the different ways to configure `DOMAIN_NAME` and `SUBDOMAIN` for the n8n Docker Compose setup, ranging from free local testing to professional production environments.

## 1. Configuration Examples
Based on the Traefik rules:
- `traefik.http.middlewares.n8n.headers.SSLHost=${DOMAIN_NAME}`
- `traefik.http.routers.n8n.rule=Host(\`${SUBDOMAIN}.${DOMAIN_NAME}\`)`

| Scenario | `DOMAIN_NAME` | `SUBDOMAIN` | Resulting URL |
| :--- | :--- | :--- | :--- |
| **Production** | `example.com` | `n8n` | `https://n8n.example.com` |
| **Alternative** | `mycompany.io` | `automation` | `https://automation.mycompany.io` |

---

## 2. Cost Comparison & Implementation Methods

### 🟢 The "Free" Way (Local Development)
Best for testing on your own machine without spending money.
- **Method:** Edit your local `hosts` file.
- **Cost:** $0
- **Setup:** 
    1. Run `sudo nano /etc/hosts` on macOS/Linux.
    2. Add: `127.0.0.1 n8n.local`
    3. Set `.env`: `DOMAIN_NAME=local`, `SUBDOMAIN=n8n`.
- **Pros:** Instant, free.
- **Cons:** Only works on your machine; no valid SSL (HTTPS).

### 🟡 The "Almost Free" Way (Dynamic DNS)
Best for making your instance accessible to the internet for free.
- **Method:** Use a Dynamic DNS provider like **DuckDNS** or **No-IP**.
- **Cost:** $0 (Free tier).
- **Setup:** Register a domain like `yourname.duckdns.org`.
- **Set `.env`:** `DOMAIN_NAME=duckdns.org`, `SUBDOMAIN=yourname`.
- **Pros:** Publicly accessible, supports Let's Encrypt SSL.
- **Cons:** Unprofessional domain name.

### 🔵 The "Professional & Cheap" Way (Real Domain)
Best for production or a professional portfolio.
- **Method:** Buy a low-cost TLD (Top Level Domain) and use **Cloudflare**.
- **Cost:** ~$2 to $12 per year.
- **Strategy:**
    1. **Buy a cheap TLD:** Look for `.xyz`, `.top`, or `.site` (often $1-2 for the first year).
    2. **DNS Management:** Use **Cloudflare's Free Plan** for DNS and free SSL certificates.
- **Pros:** Professional appearance, full control, secure.
- **Cons:** Small annual recurring cost.

## Summary Table

| Method | Cost | Professionalism | Accessibility | SSL/HTTPS |
| :--- | :--- | :--- | :--- | :--- |
| **Hosts File** | $0 | Low | Local Only | None/Self-signed |
| **DuckDNS** | $0 | Medium-Low | Public | Yes |
| **Cheap TLD** | ~$2-12/yr | High | Public | Yes |
