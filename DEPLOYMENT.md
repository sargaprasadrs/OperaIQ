# Deployment Guide for OperaiQ

## Local Development

### Quick Start
```bash
./setup.sh          # On macOS/Linux
setup.bat           # On Windows
```

Then follow the prompts.

### Manual Setup

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env

# Update .env with your API keys
python main.py
```

#### Frontend
```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

## Docker Deployment

### Single Command
```bash
docker-compose up
```

### Production Build
```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## Environment Variables

### Backend (.env)

| Variable | Default | Description |
|----------|---------|-------------|
| DATABASE_URL | sqlite:///./operaiq.db | Database connection string |
| OCR_ENGINE | paddleocr | OCR backend (paddleocr/tesseract) |
| AI_MODEL | gemini-pro | AI model name |
| GEMINI_API_KEY | (empty) | Google Gemini API key |
| CONFIDENCE_THRESHOLD | 0.6 | Minimum confidence for extraction |
| MAX_UPLOAD_SIZE | 52428800 | Max file size in bytes (50MB) |
| CORS_ORIGINS | ["http://localhost:3000"] | Allowed frontend origins |

### Frontend (.env.local)

| Variable | Default | Description |
|----------|---------|-------------|
| NEXT_PUBLIC_API_URL | http://localhost:8000/api | Backend API URL |

## Database Setup

### SQLite (Default)
- Automatically created at `operaiq.db`
- No configuration needed

### PostgreSQL

1. Install PostgreSQL

2. Create database:
```bash
createdb operaiq
```

3. Update .env:
```
DATABASE_URL=postgresql://user:password@localhost:5432/operaiq
```

4. The application will automatically create tables on first run

## API Key Setup

### Getting Gemini API Key

1. Visit https://ai.google.dev/
2. Click "Get API Key"
3. Create new API key in Google Cloud Console
4. Add to `.env`:
```
GEMINI_API_KEY=your_key_here
```

## Deployment Scenarios

### Heroku

1. Create Heroku app
2. Add buildpacks:
   - heroku/python
   - heroku/nodejs

3. Set environment variables:
```bash
heroku config:set DATABASE_URL=postgresql://...
heroku config:set GEMINI_API_KEY=your_key
```

4. Deploy:
```bash
git push heroku main
```

### AWS

1. Use Elastic Container Service (ECS) with Docker images
2. Use RDS for PostgreSQL database
3. Use S3 for file uploads
4. Use CloudFront for CDN

### DigitalOcean App Platform

1. Connect GitHub repository
2. Configure app.yaml
3. Set environment variables
4. Deploy

### Self-Hosted (VPS)

1. SSH into server
2. Clone repository
3. Install Docker
4. Run `docker-compose up -d`
5. Set up Nginx reverse proxy
6. Configure SSL with Let's Encrypt

## Performance Optimization

### Backend
- Use PostgreSQL instead of SQLite for production
- Enable database connection pooling
- Use Redis for caching
- Deploy multiple workers with Gunicorn

### Frontend
- Enable Next.js caching
- Use CDN for static files
- Enable gzip compression
- Implement image optimization

### OCR
- Use GPU for faster processing if available
- Implement request queuing for concurrent uploads
- Cache OCR results

## Monitoring

### Health Checks
- Frontend: http://localhost:3000
- Backend: http://localhost:8000/health

### Logging
- Backend: Check logs in `logs/` directory
- Frontend: Check browser console and server logs

### Database Backups
```bash
# SQLite
cp operaiq.db operaiq.db.backup

# PostgreSQL
pg_dump operaiq > backup.sql
```

## Troubleshooting

### Backend won't start
1. Check Python version: `python --version` (should be 3.11+)
2. Check dependencies: `pip list`
3. Check .env file
4. Check port 8000 availability: `lsof -i :8000`

### Frontend won't start
1. Check Node version: `node --version` (should be 18+)
2. Clear cache: `rm -rf .next node_modules`
3. Reinstall: `npm install`
4. Check .env.local

### OCR not working
1. Ensure PaddleOCR is installed
2. Check Python version compatibility
3. Check system dependencies (libsm6, libxext6, etc.)

### Database errors
1. Check DATABASE_URL format
2. Ensure database is running
3. Check file permissions for SQLite
4. Review database logs

## Scaling Strategy

1. **Phase 1**: Single server deployment
2. **Phase 2**: Separate backend/frontend servers
3. **Phase 3**: Load balancer + multiple backend instances
4. **Phase 4**: Kubernetes deployment with auto-scaling
5. **Phase 5**: Microservices architecture with independent scaling

## Security Checklist

- [ ] Change default credentials
- [ ] Set strong GEMINI_API_KEY
- [ ] Enable HTTPS
- [ ] Configure CORS properly
- [ ] Set database password
- [ ] Enable database backups
- [ ] Implement rate limiting
- [ ] Add request validation
- [ ] Enable CSRF protection
- [ ] Regular security updates

## Support

For issues and questions:
1. Check README.md
2. Review API documentation at `/docs`
3. Check logs for error messages
4. Create GitHub issue with details
