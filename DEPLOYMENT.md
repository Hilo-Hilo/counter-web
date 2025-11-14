# Deployment Guide

This guide walks you through deploying your real-time counter app to production.

## Architecture Overview

- **Database**: Neon (Free PostgreSQL)
- **Backend**: Railway (FastAPI + Python)
- **Frontend**: Vercel (Next.js)

---

## Step 1: Deploy Database (Neon)

### Why Neon?
- Free tier with 0.5 GB storage
- Serverless PostgreSQL
- No credit card required
- Great for hobby projects

### Instructions:

1. **Sign up at [neon.tech](https://neon.tech)**
   - Use your GitHub account for easy signup

2. **Create a new project**
   - Name: `counter-app`
   - Region: Choose closest to you

3. **Get your connection string**
   - Go to Dashboard → Connection Details
   - Copy the connection string (format: `postgresql://user:password@host/dbname`)
   - Save this for later!

4. **Initialize the database**
   ```bash
   # Update your local .env with the Neon connection string
   cd backend
   # Edit .env and replace DATABASE_URL with your Neon URL
   
   # Run initialization
   python init_db.py
   ```

**Alternative Database Options:**
- **Supabase**: Free PostgreSQL with additional features
- **Railway**: Database + backend in one platform ($5/month)
- **Heroku Postgres**: Free tier available

---

## Step 2: Deploy Backend (Railway)

### Why Railway?
- Free $5 credit monthly (enough for hobby projects)
- Automatic HTTPS
- Easy GitHub deployments
- Supports Python/FastAPI out of the box

### Instructions:

1. **Prepare your backend for deployment**

Create `backend/Procfile`:
```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

Create `backend/runtime.txt` (optional):
```
python-3.11
```

2. **Sign up at [railway.app](https://railway.app)**
   - Use GitHub login

3. **Create a new project**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository
   - Select the `backend` directory as root

4. **Set environment variables**
   Go to Variables tab and add:
   ```
   DATABASE_URL=postgresql+psycopg://[your-neon-connection-string]
   JWT_SECRET=your-super-secret-production-key-change-this
   JWT_ALGORITHM=HS256
   JWT_EXPIRATION_DAYS=7
   PORT=8000
   ```

5. **Deploy!**
   - Railway will automatically build and deploy
   - You'll get a URL like: `https://your-app.up.railway.app`

6. **Initialize the database**
   - Once deployed, go to the Railway dashboard
   - Open the service logs to verify it started
   - Your backend API is now live!

**Alternative Backend Options:**
- **Render**: Free tier available
- **Fly.io**: Free tier with generous limits
- **DigitalOcean App Platform**: $5/month

---

## Step 3: Deploy Frontend (Vercel)

### Why Vercel?
- Created by Next.js team
- Free tier is generous
- Automatic HTTPS
- Global CDN
- Perfect for Next.js apps

### Instructions:

1. **Update environment variables**

Create `.env.production` in the root:
```
NEXT_PUBLIC_API_URL=https://your-backend.up.railway.app
NEXT_PUBLIC_WS_URL=wss://your-backend.up.railway.app
```

2. **Sign up at [vercel.com](https://vercel.com)**
   - Use GitHub login

3. **Import your project**
   - Click "Add New" → "Project"
   - Import from your GitHub repository
   - Vercel will auto-detect Next.js

4. **Configure build settings**
   - Framework Preset: **Next.js**
   - Root Directory: `./` (project root)
   - Build Command: `npm run build`
   - Output Directory: `.next`

5. **Add environment variables**
   In the Environment Variables section:
   ```
   NEXT_PUBLIC_API_URL = https://your-backend.up.railway.app
   NEXT_PUBLIC_WS_URL = wss://your-backend.up.railway.app
   ```

6. **Deploy!**
   - Click Deploy
   - Vercel will build and deploy your app
   - You'll get a URL like: `https://your-app.vercel.app`

---

## Step 4: Update CORS (Backend)

After deploying the frontend, update your backend CORS settings:

**Edit `backend/main.py`:**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-app.vercel.app",  # Your Vercel URL
        "http://localhost:3000",  # Keep for local development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Commit and push this change. Railway will auto-deploy.

---

## Verification Checklist

After deployment, test these:

- [ ] Visit your Vercel URL
- [ ] Register a new account
- [ ] Login works
- [ ] Counter increments
- [ ] Counter clears
- [ ] Open in two browser windows - verify real-time sync
- [ ] Check WebSocket shows "Connected"

---

## Environment Variables Reference

### Backend (Railway)
```bash
DATABASE_URL=postgresql+psycopg://user:pass@host/db
JWT_SECRET=your-secret-key-minimum-32-characters-long
JWT_ALGORITHM=HS256
JWT_EXPIRATION_DAYS=7
PORT=8000
```

### Frontend (Vercel)
```bash
NEXT_PUBLIC_API_URL=https://your-backend.railway.app
NEXT_PUBLIC_WS_URL=wss://your-backend.railway.app
```

---

## Custom Domain (Optional)

### For Frontend (Vercel):
1. Go to Project Settings → Domains
2. Add your domain (e.g., `counter.yourdomain.com`)
3. Follow DNS setup instructions

### For Backend (Railway):
1. Go to Settings → Domains
2. Add your custom domain
3. Update DNS records as instructed

---

## Cost Breakdown

### Free Tier (Recommended for starting):
- **Neon**: Free (0.5 GB storage)
- **Railway**: Free $5/month credit (covers small apps)
- **Vercel**: Free (unlimited for personal use)

**Total: $0/month for hobby use**

### Paid Options (For scaling):
- **Railway**: $5/month (500 hours runtime)
- **Neon**: $19/month for more storage
- **Vercel**: Free for personal, $20/month for team

---

## Monitoring & Logs

### Railway (Backend):
- View logs in real-time from dashboard
- Check deployment status
- View metrics (CPU, memory, requests)

### Vercel (Frontend):
- View deployment logs
- Analytics dashboard
- Performance insights

---

## Troubleshooting

### "Database connection failed"
- Check DATABASE_URL format: must use `postgresql+psycopg://`
- Verify Neon database is running
- Check firewall/network settings

### "CORS error" on frontend
- Verify your Vercel URL is in backend CORS origins
- Check that both HTTP and HTTPS are handled
- Make sure to redeploy backend after CORS changes

### "WebSocket connection failed"
- Ensure WS_URL uses `wss://` (not `ws://`) for HTTPS sites
- Check backend WebSocket endpoint is accessible
- Verify JWT token is valid

### Backend won't start
- Check Railway logs for errors
- Verify all environment variables are set
- Check `requirements.txt` has correct versions

---

## Alternative: All-in-One Deployment (Railway)

You can deploy everything on Railway:

1. **Database**: Add PostgreSQL service in Railway
2. **Backend**: Deploy from GitHub
3. **Frontend**: Deploy as separate service

This keeps everything in one platform but costs more (~$5-10/month).

---

## Next Steps

After deployment:
1. Test thoroughly with multiple users
2. Set up monitoring (Railway & Vercel have built-in tools)
3. Consider adding:
   - Error tracking (Sentry)
   - Analytics (Vercel Analytics)
   - Uptime monitoring (UptimeRobot)

---

## Quick Deploy Commands

```bash
# Push changes to trigger auto-deploy
git add .
git commit -m "Deploy to production"
git push origin main

# Railway and Vercel will auto-deploy on push!
```

---

## Security Checklist

Before going live:
- [ ] Change JWT_SECRET to a strong random value
- [ ] Use HTTPS/WSS (Railway & Vercel provide this automatically)
- [ ] Set up CORS properly (whitelist only your domains)
- [ ] Enable rate limiting (add to FastAPI middleware)
- [ ] Review database connection security
- [ ] Set up environment variables securely (never commit .env files)

---

## Support Resources

- **Railway**: [railway.app/help](https://railway.app/help)
- **Vercel**: [vercel.com/docs](https://vercel.com/docs)
- **Neon**: [neon.tech/docs](https://neon.tech/docs)

