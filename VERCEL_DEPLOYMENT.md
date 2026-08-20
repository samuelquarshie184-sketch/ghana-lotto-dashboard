# Vercel Deployment Guide for Ghana Lotto Analytics

## ⚠️ Important Vercel Limitations

1. **Database resets on cold starts** - Vercel's filesystem is ephemeral. Your database will reset when the function hasn't been called for a while.
2. **10-second timeout** - Scraping operations may timeout on Vercel's free tier.
3. **Read-only filesystem** - Database is stored in `/tmp/` which is cleared between deployments.

## Deployment Steps

### 1. Prepare Your GitHub Repository

Make sure these files are in your repo:
- `api/index.py` (Vercel entry point)
- `vercel.json` (Vercel configuration)
- `database.py` (updated with Vercel path detection)
- All other project files

### 2. Deploy to Vercel

#### Option A: Vercel CLI
```bash
# Install Vercel CLI
npm install -g vercel

# Login
vercel login

# Deploy
vercel --prod
```

#### Option B: Vercel Dashboard
1. Go to https://vercel.com/new
2. Import your GitHub repository
3. Vercel will auto-detect the Python project
4. Click "Deploy"

### 3. Environment Variables (Optional)

In Vercel dashboard → Settings → Environment Variables:
- `VERCEL` = `1` (auto-set by Vercel)
- `FLASK_SECRET_KEY` = your secret key

### 4. Test Your Deployment

After deployment:
1. Visit your Vercel URL
2. The app should load with sample data
3. Try fetching live data from the Admin panel

## Troubleshooting

### "Function Invocation Failed"
- Check Vercel function logs in the dashboard
- Common issues: missing dependencies, import errors

### Database Not Persisting
- This is expected on Vercel
- Use Render for persistent database (recommended)

### Scraping Timeouts
- Vercel free tier has 10-second timeout
- Use Render for scraping (no timeout)

## Recommendation

For this app, **Render is much better** because:
- ✅ Persistent database (never resets)
- ✅ No timeout issues
- ✅ Better for scraping
- ✅ Free tier works great

Deploy to Render: https://render.com

## Files Modified for Vercel

- `api/index.py` - Vercel entry point
- `vercel.json` - Vercel routing configuration
- `database.py` - Uses `/tmp/` on Vercel
