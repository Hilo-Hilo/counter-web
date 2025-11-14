# 📋 Deployment Checklist

Use this checklist to track your deployment progress.

## Pre-Deployment Setup

- [ ] Code is working locally (both frontend and backend)
- [ ] All tests pass
- [ ] Git repository is created and code is pushed to GitHub
- [ ] No sensitive data in code (all secrets in .env files)

## Step 1: Database Setup

- [ ] Create account on [neon.tech](https://neon.tech)
- [ ] Create new PostgreSQL database project
- [ ] Copy connection string
- [ ] Update connection string format to `postgresql+psycopg://...`
- [ ] Run `python backend/init_db.py` to initialize tables
- [ ] Verify tables exist: users, counter

**Connection String:**
```
postgresql+psycopg://[user]:[password]@[host]/[database]
```

## Step 2: Backend Deployment

- [ ] Create account on [railway.app](https://railway.app)
- [ ] Create new project from GitHub repo
- [ ] Set root directory to `backend`
- [ ] Configure environment variables:
  - [ ] `DATABASE_URL` (from Neon)
  - [ ] `JWT_SECRET` (generate with `openssl rand -hex 32`)
  - [ ] `JWT_ALGORITHM` = `HS256`
  - [ ] `JWT_EXPIRATION_DAYS` = `7`
  - [ ] `PORT` = `8000`
- [ ] Wait for deployment to complete
- [ ] Copy the Railway URL (e.g., `https://xxx.up.railway.app`)
- [ ] Test API: Visit `https://your-backend.up.railway.app/docs`

## Step 3: Frontend Deployment

- [ ] Create account on [vercel.com](https://vercel.com)
- [ ] Import GitHub repository
- [ ] Configure environment variables:
  - [ ] `NEXT_PUBLIC_API_URL` = `https://your-backend.up.railway.app`
  - [ ] `NEXT_PUBLIC_WS_URL` = `wss://your-backend.up.railway.app`
- [ ] Deploy
- [ ] Copy the Vercel URL (e.g., `https://your-app.vercel.app`)

## Step 4: Update CORS Settings

- [ ] Edit `backend/main.py`
- [ ] Update `allow_origins` to include your Vercel URL:
  ```python
  allow_origins=[
      "https://your-app.vercel.app",
      "http://localhost:3000",
  ],
  ```
- [ ] Commit and push changes
- [ ] Verify Railway auto-deploys the update

## Step 5: Testing

- [ ] Visit your Vercel URL
- [ ] Register a new user account
- [ ] Login successfully
- [ ] Test increment button - counter goes up
- [ ] Test clear button - counter resets to 0
- [ ] Open app in second browser/tab
- [ ] Verify real-time sync works between tabs
- [ ] Check WebSocket status shows "Connected"
- [ ] Test on mobile device
- [ ] Test logout functionality

## Step 6: Monitoring Setup (Optional)

- [ ] Check Railway dashboard for backend metrics
- [ ] Check Vercel dashboard for frontend analytics
- [ ] Set up error tracking (optional - Sentry)
- [ ] Set up uptime monitoring (optional - UptimeRobot)

## Important URLs

Save these for future reference:

**Production:**
- Frontend URL: `https://_________________.vercel.app`
- Backend URL: `https://_________________.up.railway.app`
- API Docs: `https://_________________.up.railway.app/docs`

**Dashboards:**
- Neon: https://console.neon.tech
- Railway: https://railway.app/dashboard
- Vercel: https://vercel.com/dashboard

## Security Checklist

- [ ] JWT_SECRET is different from local development
- [ ] CORS only allows your specific domains (not "*")
- [ ] Environment variables are set in platform dashboards (not in code)
- [ ] `.env` files are in `.gitignore`
- [ ] HTTPS/WSS is enabled (automatic on Railway & Vercel)
- [ ] Database credentials are secure

## Troubleshooting

### If frontend can't connect to backend:
1. Check environment variables in Vercel
2. Verify backend is running in Railway
3. Check CORS settings in backend
4. Look at browser console for errors

### If WebSocket fails:
1. Ensure using `wss://` (not `ws://`)
2. Check JWT token is valid
3. Verify backend WebSocket endpoint works
4. Check Railway logs for connection errors

### If database connection fails:
1. Verify DATABASE_URL format
2. Check Neon database is active
3. Ensure `postgresql+psycopg://` prefix is used
4. Test connection from Railway logs

## Rollback Plan

If something goes wrong:

**Railway (Backend):**
- Go to Deployments tab
- Click "Redeploy" on previous working version

**Vercel (Frontend):**
- Go to Deployments tab
- Click "Promote to Production" on previous version

## Next Steps After Deployment

- [ ] Share your app URL with friends
- [ ] Add custom domain (optional)
- [ ] Set up monitoring alerts
- [ ] Document any custom configuration
- [ ] Plan for scaling if traffic increases

## Cost Tracking

**Current monthly costs:**
- Neon: $0 (Free tier)
- Railway: $0 (Free $5 credit)
- Vercel: $0 (Free for personal)

**Total: $0/month** 🎉

## Support

Need help? Check:
- [DEPLOYMENT.md](DEPLOYMENT.md) - Detailed guide
- [DEPLOY_QUICK_START.md](DEPLOY_QUICK_START.md) - Quick steps
- Railway docs: https://docs.railway.app
- Vercel docs: https://vercel.com/docs
- Neon docs: https://neon.tech/docs

---

**Last Updated:** After deployment
**Status:** [ ] Not Started  [ ] In Progress  [ ] Complete ✅

