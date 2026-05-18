# SEO Audit Tool — Vercel Deployment Guide

## Project Structure

```
seo_audit_vercel/
├── api/
│   ├── audit_start.py   ← Receives form submission, returns job_id (fast, <5s)
│   ├── audit_poll.py    ← Client polls this every 4s to check job status
│   └── audit_run.py     ← Runs the full Claude AI audit (long, up to 5 min)
├── public/
│   └── index.html       ← Full frontend UI
├── requirements.txt     ← Python dependencies
├── vercel.json          ← Vercel routing + function config
└── README.md
```

---

## Step 1 — Push to GitHub

```bash
# In this folder:
git init
git add .
git commit -m "SEO Audit Tool"
git branch -M main

# Create a repo on github.com, then:
git remote add origin https://github.com/YOURUSERNAME/seo-audit-tool.git
git push -u origin main
```

---

## Step 2 — Deploy to Vercel

1. Go to **vercel.com** → Sign up / Log in (free)
2. Click **"Add New Project"**
3. Import your GitHub repo
4. Leave all settings as default — Vercel auto-detects Python
5. Click **"Deploy"**

Your tool will be live at: `https://seo-audit-tool-xxx.vercel.app`

---

## Step 3 — Add Environment Variable (REQUIRED)

In Vercel dashboard → Your Project → **Settings → Environment Variables**:

| Name | Value |
|------|-------|
| `ANTHROPIC_API_KEY` | `sk-ant-your-key-here` |

Get your key at: **console.anthropic.com**

After adding, go to **Deployments → Redeploy** (required for env vars to take effect).

---

## Step 4 (Optional but Recommended) — Add Upstash Redis for Job Storage

Vercel serverless functions are stateless — each invocation is isolated.
Without Redis, job results may not persist between `audit_run` and `audit_poll` calls.

**Free fix: Upstash Redis (free tier, no credit card)**

1. Go to **upstash.com** → Create account → Create Redis database (free)
2. Copy **REST URL** and **REST Token**
3. Add to Vercel env vars:
   - `UPSTASH_REDIS_REST_URL` = `https://xxx.upstash.io`
   - `UPSTASH_REDIS_REST_TOKEN` = `your-token`
4. Add to `requirements.txt`:
   ```
   upstash-redis>=1.0.0
   ```
5. Push to GitHub → Vercel auto-redeploys

---

## Embed on Your Website

### Option A — Simple iframe

```html
<!-- Paste anywhere in your page -->
<iframe
  src="https://your-project.vercel.app"
  width="100%"
  height="900"
  frameborder="0"
  style="border-radius:12px; box-shadow:0 4px 32px rgba(0,0,0,0.12);"
  loading="lazy"
></iframe>
```

### Option B — Full-page responsive embed (recommended)

```html
<div style="position:relative; width:100%; padding-bottom:85vh; height:0; overflow:hidden;">
  <iframe
    src="https://your-project.vercel.app"
    style="position:absolute; top:0; left:0; width:100%; height:100%;
           border:none; border-radius:12px;"
    loading="lazy"
  ></iframe>
</div>
```

### Option C — WordPress (using a plugin)

1. Install plugin: **"Advanced iFrame"** or **"Iframe"** from WordPress plugin directory
2. Add a new page or use a block
3. Paste your Vercel URL into the plugin settings
4. Or use the **HTML/Custom HTML** block and paste Option A or B directly

### Option D — Webflow

1. Add an **Embed** element to your page
2. Paste the iframe code from Option A or B
3. Publish

### Option E — Wix

1. Add → **Embed** → **Embed a Site**
2. Enter your Vercel URL
3. Resize and publish

---

## Vercel Plan Comparison

| Feature | Hobby (Free) | Pro ($20/mo) |
|---------|-------------|--------------|
| Function timeout | 60s | **300s** ✅ |
| Bandwidth | 100GB | 1TB |
| Custom domain | ✅ | ✅ |
| **Works for this tool?** | ⚠️ Borderline* | ✅ Yes |

*Hobby tier: Simple sites audit in ~45s (fine). Complex sites may hit 60s limit.
**Recommendation:** Start free, upgrade to Pro if you get timeout errors.

---

## Custom Domain (Optional)

In Vercel dashboard → Your Project → **Settings → Domains**:
- Add `seoaudit.yourdomain.com`
- Follow DNS instructions (add CNAME record in your domain registrar)

Then embed: `src="https://seoaudit.yourdomain.com"`

---

## Troubleshooting

**"Audit timed out"** → Upgrade to Vercel Pro for 300s timeout, or add Upstash Redis

**"Could not parse audit data"** → Claude returned malformed JSON. Retry — this is rare

**Blank page on embed** → Some sites block iframes. Add to your Vercel project:
```json
// vercel.json — add headers section:
{
  "headers": [
    {
      "source": "/(.*)",
      "headers": [{"key": "X-Frame-Options", "value": "ALLOWALL"}]
    }
  ]
}
```

**CORS errors** → Already handled in api files with `Access-Control-Allow-Origin: *`
