# 🚀 Quick Deploy Guide

Follow these steps in order for the fastest deployment:

## ⏱️ 15-Minute Deployment

### Step 1: Database (5 minutes)

1. Go to **[neon.tech](https://neon.tech)** → Sign up with GitHub
2. Create new project → Name it "counter-app"
3. **Copy the connection string** - looks like:
   ```
   postgresql://user:pass@ep-xxx.us-east-2.aws.neon.tech/neondb
   ```
4. Initialize database:
   ```bash
   cd backend
   # Update .env with Neon URL (change postgresql:// to postgresql+psycopg://)
   python init_db.py
   ```

### Step 2: Backend (5 minutes)

1. Go to **[railway.app](https://railway.app)** → Login with GitHub
2. New Project → Deploy from GitHub → Select your repo
3. **Set Root Directory** to `backend`
4. Add these environment variables:
   - `DATABASE_URL`: Your Neon connection string (use `postgresql+psycopg://`)
   - `JWT_SECRET`: Generate with `openssl rand -hex 32`
   - `JWT_ALGORITHM`: `HS256`
   - `JWT_EXPIRATION_DAYS`: `7`
   - `PORT`: `8000`
5. **Save your Railway URL** (e.g., `https://counter-backend.up.railway.app`)

### Step 3: Frontend (5 minutes)

1. Go to **[vercel.com](https://vercel.com)** → Login with GitHub
2. New Project → Import your repo
3. Add environment variables:
   - `NEXT_PUBLIC_API_URL`: `https://your-backend.up.railway.app`
   - `NEXT_PUBLIC_WS_URL`: `wss://your-backend.up.railway.app`
4. Deploy!

### Step 4: Update CORS (2 minutes)

Edit `backend/main.py` line 16-19, change:
```python
allow_origins=["*"],  # Change this
```

To:
```python
allow_origins=[
    "https://your-app.vercel.app",  # Your actual Vercel URL
    "http://localhost:3000",  # For local dev
],
```

Commit and push:
```bash
git add .
git commit -m "Update CORS for production"
git push
```

Railway will auto-redeploy!

## ✅ Test Your Deployment

1. Open your Vercel URL
2. Register an account
3. Test increment and clear
4. Open in 2 browser tabs - verify real-time sync!

## 🔑 Important URLs to Save

- **Frontend**: `https://your-app.vercel.app`
- **Backend**: `https://your-backend.up.railway.app`
- **Database**: Neon dashboard
- **API Docs**: `https://your-backend.up.railway.app/docs`

## 💰 Cost

All free for hobby use:
- Neon: Free tier (0.5GB)
- Railway: $5/month credit (free)
- Vercel: Unlimited for personal

## 🐛 Troubleshooting

**Backend won't start?**
```bash
# Check Railway logs in dashboard
# Make sure DATABASE_URL uses postgresql+psycopg://
```

**Frontend can't connect?**
```bash
# Verify environment variables in Vercel dashboard
# Check CORS settings in backend/main.py
```

**Database connection error?**
```bash
# Verify Neon database is active
# Check connection string format
```

## 📚 More Details

See `DEPLOYMENT.md` for complete documentation with alternatives and advanced options.

## 🎉 You're Live!

Share your app:
- Send the Vercel URL to friends
- Test with multiple devices
- See real-time updates in action!

