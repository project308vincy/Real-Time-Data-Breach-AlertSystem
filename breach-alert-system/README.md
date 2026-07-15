# Real-Time Data Breach Alert System

A comprehensive, production-ready data breach monitoring and alert system designed for India's Legal & Government Ecosystem. The system continuously monitors multiple data breach sources, detects exposure of sensitive user/organizational data, and provides real-time alerts with actionable mitigation recommendations.

## Features

- **Continuous Breach Monitoring**: Scans public breach databases, dark web sources, and security forums
- **Real-Time Alerts**: Email, SMS, and Push notifications within 60 seconds of breach detection
- **AI-Powered Severity Scoring**: Machine learning model to assess breach severity (Low/Medium/High/Critical)
- **Multi-Identifier Support**: Monitor emails, phone numbers, and domains
- **Organizational Dashboard**: Track multiple accounts, view breach history, and generate compliance reports
- **Password Strength Checker**: K-anonymity based password verification using HIBP API
- **Chrome Browser Extension**: Real-time warnings when visiting sites with known breaches
- **Legal Compliance**: Integrated with DPDP Act 2023 and Section 43A of IT Act guidelines
- **CERT-In Integration**: Links breaches with government cybersecurity advisories

## Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **Task Queue**: Celery with Redis
- **Database**: PostgreSQL 15
- **ML Model**: Scikit-Learn (GradientBoostingClassifier)
- **HTTP Client**: httpx (async)
- **Database Driver**: asyncpg
- **Notifications**: 
  - Email: smtplib
  - SMS: Twilio
  - Push: Firebase Admin SDK

### Frontend
- **Framework**: React 18 with Vite
- **Charts**: Recharts
- **HTTP Client**: Axios
- **Styling**: Tailwind CSS

### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Message Broker**: Redis 7
- **Database**: PostgreSQL 15

## Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Node.js 18+ (for local development)
- PostgreSQL 15+ (for local development)
- Redis 7+ (for local development)

## Quick Start with Docker

### 1. Clone the Repository

```bash
git clone <repository-url>
cd breach-alert-system
```

### 2. Configure Environment Variables

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit `.env` with your actual configuration:

```env
# Database Configuration
DB_HOST=postgres
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=breach_alerts

# Celery Configuration
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0

# SMTP Configuration (Email Notifications)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-app-password

# Twilio Configuration (SMS Notifications)
TWILIO_SID=your-twilio-sid
TWILIO_TOKEN=your-twilio-token
TWILIO_FROM=+1234567890

# Firebase Configuration (Push Notifications)
FIREBASE_CREDENTIALS_JSON=/path/to/firebase-credentials.json

# Notification Test Configuration
NOTIFICATION_EMAIL=admin@example.com
NOTIFICATION_PHONE=+919876543210
FIREBASE_TEST_TOKEN=your-firebase-device-token
```

### 3. Start All Services

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database
- Redis message broker
- FastAPI backend server
- Celery worker
- Celery beat scheduler
- React frontend development server

### 4. Access the Application

- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Manual Setup (Local Development)

### Backend Setup

1. **Navigate to backend directory**:
```bash
cd backend
```

2. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up PostgreSQL database**:
```bash
# Create database
createdb breach_alerts

# Run schema
psql breach_alerts < schema.sql
```

5. **Configure environment variables**:
```bash
cp ../.env.example .env
# Edit .env with your configuration
```

6. **Start Redis**:
```bash
redis-server
```

7. **Start backend server**:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

8. **Start Celery worker** (in a new terminal):
```bash
cd backend
source venv/bin/activate
celery -A celery_app worker --loglevel=info
```

9. **Start Celery beat** (in another new terminal):
```bash
cd backend
source venv/bin/activate
celery -A celery_app beat --loglevel=info
```

### Frontend Setup

1. **Navigate to frontend directory**:
```bash
cd frontend
```

2. **Install dependencies**:
```bash
npm install
```

3. **Configure environment**:
```bash
cp ../.env.example .env
# Set VITE_API_URL=http://localhost:8000
```

4. **Start development server**:
```bash
npm run dev
```

## API Endpoints

### Register Identifier for Monitoring
```bash
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{"identifier": "user@example.com", "type": "email", "user_id": 1}'
```

### Get Dashboard Data
```bash
curl http://localhost:8000/api/dashboard
```

### Trigger Immediate Breach Check
```bash
curl -X POST http://localhost:8000/api/check-breach \
  -H "Content-Type: application/json" \
  -d '{"identifier_hash": "abc123..."}'
```

### Resolve Alert
```bash
curl -X POST http://localhost:8000/api/resolve-alert \
  -H "Content-Type: application/json" \
  -d '{"alert_id": 1}'
```

### Check Password
```bash
curl -X POST "http://localhost:8000/api/check-password?password=yourpassword"
```

## Chrome Browser Extension

### Loading the Extension

1. Open Chrome and navigate to `chrome://extensions/`
2. Enable "Developer mode" (toggle in top right)
3. Click "Load unpacked"
4. Select the `extension/` directory from the project

### Extension Features

- **Daily Updates**: Automatically fetches latest breach data from HIBP API
- **Real-Time Warnings**: Shows red banner on sites with known data breaches
- **Session-Based Dismissal**: Dismissed banners won't reappear in the same session
- **Manual Refresh**: Force update breach data via extension popup

### Testing the Extension

1. Visit a website with a known data breach (e.g., a site from HIBP's list)
2. You should see a red warning banner at the top of the page
3. Click "Dismiss" to remove the banner for the current session

## Database Schema

The system uses PostgreSQL with the following tables:

- **users**: User accounts and contact information
- **monitored_identifiers**: Identifiers being monitored (emails, phones, domains)
- **breach_alerts**: Detected breach alerts with severity scores
- **notifications_sent**: Notification delivery history

See `backend/schema.sql` for complete schema definition.

## Celery Tasks

### Scheduled Tasks

- **scan_all_identifiers**: Runs every 5 minutes to check all monitored identifiers
- **cleanup_old_alerts**: Runs daily to remove resolved alerts older than 90 days
- **retry_failed_notifications**: Runs hourly to retry failed notifications

### Manual Task Execution

```bash
# Trigger immediate scan
celery -A celery_app call backend.scanner.scan_all_identifiers

# Check specific identifier
celery -A celery_app call backend.scanner.check_breach --args='["identifier_hash"]'
```

## Security Considerations

- **K-Anonymity**: Password checking uses HIBP's k-anonymity model - never sends full passwords
- **SHA-256 Hashing**: All identifiers are hashed before storage
- **Encrypted Storage**: User data is encrypted at rest
- **API Rate Limiting**: Implement rate limiting for production deployments
- **Environment Variables**: Sensitive credentials stored in environment variables, not code

## Compliance

The system is designed to comply with:

- **DPDP Act 2023**: Digital Personal Data Protection Act
- **Section 43A of IT Act**: Data protection and privacy requirements
- **CERT-In Guidelines**: Indian Computer Emergency Response Team advisories

## Monitoring and Logs

### View Celery Logs

```bash
# Worker logs
docker-compose logs celery-worker

# Beat logs
docker-compose logs celery-beat

# Backend logs
docker-compose logs backend
```

### Database Queries

```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U postgres -d breach_alerts

# View recent alerts
SELECT * FROM breach_alerts ORDER BY detected_at DESC LIMIT 10;

# View notification history
SELECT * FROM notifications_sent ORDER BY sent_at DESC LIMIT 10;
```

## Troubleshooting

### Backend Not Starting

- Check PostgreSQL is running: `docker-compose ps postgres`
- Verify database connection in `.env`
- Check backend logs: `docker-compose logs backend`

### Celery Tasks Not Running

- Verify Redis is running: `docker-compose ps redis`
- Check Celery worker logs: `docker-compose logs celery-worker`
- Ensure broker URL is correct in `.env`

### Frontend Not Connecting to Backend

- Verify backend is running: `curl http://localhost:8000/health`
- Check `VITE_API_URL` in frontend `.env`
- Ensure CORS is configured (default allows all origins)

### Notifications Not Sending

- Verify SMTP/Twilio/Firebase credentials in `.env`
- Check notification logs in database
- Test credentials manually using service-specific tools

## Development

### Adding New Data Sources

1. Update `scanner.py` to include new source in `check_hibp_breach()`
2. Add source type to database schema if needed
3. Update ML model training data to include new source patterns

### Extending ML Model

1. Add new features to `severity_model.py`
2. Retrain model with updated data
3. Update `predict()` function to use new features

### Adding Notification Channels

1. Add new channel method to `notifier.py`
2. Update `dispatch_breach_alert_task()` to call new channel
3. Add channel to database schema if tracking needed

## Performance Tuning

### Database Optimization

- Indexes are created on frequently queried columns
- Connection pooling configured in `db.py`
- Consider read replicas for high-traffic deployments

### Celery Optimization

- Adjust worker concurrency based on load
- Use task routing for different queue priorities
- Monitor Celery metrics with Flower

### Caching

- Implement Redis caching for frequently accessed data
- Cache HIBP API responses (respect rate limits)
- Use CDN for static frontend assets

## Deployment

### Production Considerations

1. **Environment Variables**: Use secure secret management (e.g., AWS Secrets Manager)
2. **SSL/TLS**: Enable HTTPS for all endpoints
3. **Load Balancing**: Use nginx or cloud load balancer
4. **Monitoring**: Implement application monitoring (e.g., Prometheus, Grafana)
5. **Backups**: Regular database backups with point-in-time recovery
6. **Scaling**: Auto-scale based on traffic patterns

### Docker Production Deployment

```bash
# Build production images
docker-compose -f docker-compose.yml build

# Use production-specific compose file
docker-compose -f docker-compose.prod.yml up -d
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is developed for the Legal & Government Ecosystem under the KANADSHIELD26 initiative.

## Support

For issues and questions:
- Create an issue in the repository
- Contact the development team
- Refer to CERT-In advisories for cybersecurity guidance

## Acknowledgments

- **Have I Been Pwned (HIBP)**: For providing the breach data API
- **CERT-In**: For cybersecurity guidelines and advisories
- **Twilio**: For SMS notification services
- **Firebase**: For push notification infrastructure

## Version History

- **v1.0.0** (2024): Initial release with core breach monitoring and alerting features
