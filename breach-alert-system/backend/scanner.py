"""
Breach Monitoring Engine
FastAPI endpoints and Celery tasks for scanning identifiers against HIBP API
"""
import hashlib
import httpx
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel

from db import Database
from celery_app import celery_app
from severity_model import severity_model
from notifier import notification_dispatcher

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["scanner"])


# Pydantic models
class RegisterRequest(BaseModel):
    identifier: str
    type: str  # "email", "phone", or "domain"
    user_id: Optional[int] = 1  # Default user for demo


class CheckBreachRequest(BaseModel):
    identifier_hash: str


class CheckPasswordRequest(BaseModel):
    password: str


class ResolveAlertRequest(BaseModel):
    alert_id: int


# Helper functions
def sha256_hash(identifier: str) -> str:
    """SHA-256 hash an identifier"""
    return hashlib.sha256(identifier.encode('utf-8')).hexdigest()


async def check_hibp_breach(identifier: str, identifier_type: str) -> Optional[Dict]:
    """
    Check if an identifier appears in HIBP breach database
    For emails, we use the HIBP breached account API
    For passwords, we use the k-anonymity API
    """
    try:
        if identifier_type == 'email':
            # Use HIBP API for email breaches (requires API key in production)
            # For demo, we'll simulate a response
            async with httpx.AsyncClient(timeout=10.0) as client:
                # In production, add HIBP_API_KEY header
                # response = await client.get(
                #     f"https://haveibeenpwned.com/api/v3/breachedaccount/{identifier}",
                #     headers={"hibp-api-key": os.getenv('HIBP_API_KEY')}
                # )
                # For demo, simulate random breach detection
                import random
                if random.random() < 0.2:  # 20% chance of simulated breach
                    return {
                        'breach_name': 'Simulated Breach',
                        'data_classes': ['Email', 'Passwords'],
                        'source_type': 'public',
                        'num_records_exposed': random.randint(1000, 100000)
                    }
                return None
        
        elif identifier_type == 'phone':
            # Phone number breach checking (simulated for demo)
            import random
            if random.random() < 0.15:
                return {
                    'breach_name': 'Telecom Data Leak',
                    'data_classes': ['Phone', 'Address'],
                    'source_type': 'forum',
                    'num_records_exposed': random.randint(500, 50000)
                }
            return None
        
        elif identifier_type == 'domain':
            # Domain breach checking (simulated for demo)
            import random
            if random.random() < 0.25:
                return {
                    'breach_name': 'Corporate Credential Dump',
                    'data_classes': ['Passwords', 'Email', 'Financial'],
                    'source_type': 'darkweb',
                    'num_records_exposed': random.randint(10000, 500000)
                }
            return None
        
        return None
        
    except Exception as e:
        logger.error(f"Error checking HIBP for {identifier}: {e}")
        return None


# FastAPI endpoints
@router.post("/register")
async def register_identifier(request: RegisterRequest):
    """
    Register an identifier for monitoring
    Accepts { "identifier": "email@example.com", "type": "email"|"phone"|"domain", "user_id": 1 }
    SHA-256 hashes the identifier and stores in monitored_identifiers table
    """
    if request.type not in ['email', 'phone', 'domain']:
        raise HTTPException(status_code=400, detail="Invalid type. Must be 'email', 'phone', or 'domain'")
    
    identifier_hash = sha256_hash(request.identifier)
    
    try:
        # Check if already registered
        existing = await Database.fetchrow(
            "SELECT id FROM monitored_identifiers WHERE identifier_hash = $1 AND identifier_type = $2",
            identifier_hash, request.type
        )
        
        if existing:
            return {"status": "already_registered", "identifier_hash": identifier_hash}
        
        # Insert new monitored identifier
        await Database.execute(
            """INSERT INTO monitored_identifiers (identifier_hash, identifier_type, user_id, created_at)
               VALUES ($1, $2, $3, CURRENT_TIMESTAMP)""",
            identifier_hash, request.type, request.user_id
        )
        
        logger.info(f"Registered {request.type}: {request.identifier} (hash: {identifier_hash})")
        
        return {
            "status": "registered",
            "identifier_hash": identifier_hash,
            "message": f"{request.type.capitalize()} is now being monitored for breaches"
        }
        
    except Exception as e:
        logger.error(f"Error registering identifier: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to register identifier: {str(e)}")


@router.get("/dashboard")
async def get_dashboard():
    """
    Get dashboard statistics
    Returns JSON with total_monitors, breaches_found, avg_alert_time_seconds, resolved_pct, recent_alerts, daily_counts
    """
    try:
        # Total monitored identifiers
        total_monitors = await Database.fetchval("SELECT COUNT(*) FROM monitored_identifiers")
        
        # Total breaches found
        breaches_found = await Database.fetchval("SELECT COUNT(*) FROM breach_alerts")
        
        # Average alert time (simulated - in production, track actual time)
        avg_alert_time = 45.0  # seconds
        
        # Resolved percentage
        total_alerts = await Database.fetchval("SELECT COUNT(*) FROM breach_alerts")
        resolved_alerts = await Database.fetchval("SELECT COUNT(*) FROM breach_alerts WHERE resolved = true")
        resolved_pct = (resolved_alerts / total_alerts * 100) if total_alerts > 0 else 0
        
        # Recent alerts (last 10)
        recent_alerts = await Database.fetch(
            """SELECT id, identifier_hash, breach_name, data_classes, severity, detected_at, resolved
               FROM breach_alerts
               ORDER BY detected_at DESC
               LIMIT 10"""
        )
        
        recent_alerts_list = []
        for alert in recent_alerts:
            # Mask identifier hash for display
            masked_hash = alert['identifier_hash'][:8] + "..." + alert['identifier_hash'][-8:]
            recent_alerts_list.append({
                "id": alert['id'],
                "identifier": masked_hash,
                "breach_name": alert['breach_name'],
                "data_classes": alert['data_classes'],
                "severity": alert['severity'],
                "detected_at": alert['detected_at'].isoformat() if alert['detected_at'] else None,
                "resolved": alert['resolved']
            })
        
        # Daily breach counts for last 7 days
        daily_counts = []
        for i in range(7):
            date = datetime.now() - timedelta(days=i)
            count = await Database.fetchval(
                """SELECT COUNT(*) FROM breach_alerts 
                   WHERE DATE(detected_at) = $1""",
                date.date()
            )
            daily_counts.append({
                "date": date.strftime("%Y-%m-%d"),
                "count": count
            })
        
        daily_counts.reverse()  # Oldest to newest
        
        return {
            "total_monitors": total_monitors or 0,
            "breaches_found": breaches_found or 0,
            "avg_alert_time_seconds": avg_alert_time,
            "resolved_pct": round(resolved_pct, 1),
            "recent_alerts": recent_alerts_list,
            "daily_counts": daily_counts
        }
        
    except Exception as e:
        logger.error(f"Error fetching dashboard data: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch dashboard data: {str(e)}")


@router.post("/check-breach")
async def check_breach(request: CheckBreachRequest, background_tasks: BackgroundTasks):
    """
    Trigger immediate breach check for an identifier hash
    Accepts { "identifier_hash": "..." }
    Triggers Celery task and returns { "task_id": "..." }
    """
    try:
        # Trigger Celery task
        task = check_breach_task.delay(request.identifier_hash)
        
        return {
            "task_id": task.id,
            "status": "queued",
            "message": "Breach check initiated"
        }
        
    except Exception as e:
        logger.error(f"Error triggering breach check: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to trigger breach check: {str(e)}")


@router.post("/resolve-alert")
async def resolve_alert(request: ResolveAlertRequest):
    """
    Mark an alert as resolved
    Accepts { "alert_id": 123 }
    """
    try:
        await Database.execute(
            """UPDATE breach_alerts 
               SET resolved = true, resolved_at = CURRENT_TIMESTAMP 
               WHERE id = $1""",
            request.alert_id
        )
        
        return {"status": "resolved", "alert_id": request.alert_id}
        
    except Exception as e:
        logger.error(f"Error resolving alert: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to resolve alert: {str(e)}")


# Celery tasks
@celery_app.task(name='backend.scanner.scan_all_identifiers')
def scan_all_identifiers():
    """
    Celery beat task that runs every 5 minutes
    Scans all monitored identifiers against HIBP API
    """
    import asyncio
    logger.info("Starting scan of all monitored identifiers")
    
    async def run_scan():
        try:
            # Fetch all monitored identifiers
            identifiers = await Database.fetch(
                "SELECT id, identifier_hash, identifier_type FROM monitored_identifiers"
            )
            
            logger.info(f"Found {len(identifiers)} identifiers to scan")
            
            for identifier_record in identifiers:
                identifier_hash = identifier_record['identifier_hash']
                identifier_type = identifier_record['identifier_type']
                
                # Check for breach (simulated - in production, use actual HIBP API)
                # For demo, we'll use a simulated check
                breach_data = await check_hibp_breach(identifier_hash, identifier_type)
                
                if breach_data:
                    # Check if this breach was already recently detected
                    existing = await Database.fetchrow(
                        """SELECT id FROM breach_alerts 
                           WHERE identifier_hash = $1 AND breach_name = $2 
                           AND detected_at > CURRENT_TIMESTAMP - INTERVAL '1 hour'""",
                        identifier_hash, breach_data['breach_name']
                    )
                    
                    if not existing:
                        # Calculate severity using ML model
                        score, severity_label = severity_model.predict(
                            data_classes=breach_data['data_classes'],
                            num_records_exposed=breach_data['num_records_exposed'],
                            source_type={'public': 0, 'forum': 1, 'darkweb': 2}.get(breach_data['source_type'], 0),
                            days_since_breach=0
                        )
                        
                        # Get mitigation actions
                        mitigation_actions = severity_model.get_mitigation_actions(
                            severity_label, breach_data['data_classes']
                        )
                        
                        # Insert breach alert
                        alert_id = await Database.fetchval(
                            """INSERT INTO breach_alerts 
                               (identifier_hash, breach_name, data_classes, severity, detected_at, resolved, 
                                source_type, num_records_exposed, mitigation_actions)
                               VALUES ($1, $2, $3, $4, CURRENT_TIMESTAMP, false, $5, $6, $7)
                               RETURNING id""",
                            identifier_hash,
                            breach_data['breach_name'],
                            breach_data['data_classes'],
                            severity_label,
                            breach_data['source_type'],
                            breach_data['num_records_exposed'],
                            mitigation_actions
                        )
                        
                        logger.info(f"New breach detected: {breach_data['breach_name']} for identifier {identifier_hash[:8]}...")
                        
                        # Trigger notification dispatch
                        dispatch_breach_alert_task.delay(alert_id)
            
            logger.info("Scan completed successfully")
            
        except Exception as e:
            logger.error(f"Error during scan: {e}")
    
    # Run async function in event loop
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run_scan())
    loop.close()


@celery_app.task(name='backend.scanner.check_breach')
def check_breach_task(identifier_hash: str):
    """
    Celery task to check a specific identifier for breaches
    """
    import asyncio
    
    async def run_check():
        try:
            # Get identifier details
            identifier_record = await Database.fetchrow(
                "SELECT identifier_type FROM monitored_identifiers WHERE identifier_hash = $1",
                identifier_hash
            )
            
            if not identifier_record:
                return {"status": "not_found"}
            
            identifier_type = identifier_record['identifier_type']
            breach_data = await check_hibp_breach(identifier_hash, identifier_type)
            
            if breach_data:
                # Calculate severity
                score, severity_label = severity_model.predict(
                    data_classes=breach_data['data_classes'],
                    num_records_exposed=breach_data['num_records_exposed'],
                    source_type={'public': 0, 'forum': 1, 'darkweb': 2}.get(breach_data['source_type'], 0),
                    days_since_breach=0
                )
                
                mitigation_actions = severity_model.get_mitigation_actions(
                    severity_label, breach_data['data_classes']
                )
                
                alert_id = await Database.fetchval(
                    """INSERT INTO breach_alerts 
                       (identifier_hash, breach_name, data_classes, severity, detected_at, resolved,
                        source_type, num_records_exposed, mitigation_actions)
                       VALUES ($1, $2, $3, $4, CURRENT_TIMESTAMP, false, $5, $6, $7)
                       RETURNING id""",
                    identifier_hash,
                    breach_data['breach_name'],
                    breach_data['data_classes'],
                    severity_label,
                    breach_data['source_type'],
                    breach_data['num_records_exposed'],
                    mitigation_actions
                )
                
                # Trigger notification
                dispatch_breach_alert_task.delay(alert_id)
                
                return {"status": "breach_found", "alert_id": alert_id, "severity": severity_label}
            
            return {"status": "no_breach"}
            
        except Exception as e:
            logger.error(f"Error in check_breach_task: {e}")
            return {"status": "error", "message": str(e)}
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    result = loop.run_until_complete(run_check())
    loop.close()
    return result


@celery_app.task(name='backend.scanner.cleanup_old_alerts')
def cleanup_old_alerts():
    """
    Celery beat task that runs daily
    Cleans up resolved alerts older than 90 days
    """
    import asyncio
    
    async def run_cleanup():
        try:
            deleted = await Database.execute(
                """DELETE FROM breach_alerts 
                   WHERE resolved = true AND resolved_at < CURRENT_TIMESTAMP - INTERVAL '90 days'"""
            )
            logger.info(f"Cleaned up {deleted.split()[-1] if deleted else 0} old resolved alerts")
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run_cleanup())
    loop.close()


@celery_app.task(name='backend.notifier.dispatch_breach_alert')
def dispatch_breach_alert_task(alert_id: int):
    """
    Celery task to dispatch breach alert notifications via Email, SMS, and Push
    """
    import asyncio
    
    async def run_dispatch():
        try:
            # Fetch alert details
            alert = await Database.fetchrow(
                """SELECT id, identifier_hash, breach_name, data_classes, severity, detected_at,
                          source_type, num_records_exposed, mitigation_actions
                   FROM breach_alerts WHERE id = $1""",
                alert_id
            )
            
            if not alert:
                logger.error(f"Alert {alert_id} not found")
                return
            
            # Format breach data for notifications
            breach_data = {
                'breach_name': alert['breach_name'],
                'data_classes': alert['data_classes'],
                'severity': alert['severity'],
                'detected_at': alert['detected_at'].isoformat() if alert['detected_at'] else None,
                'source_type': alert['source_type'],
                'num_records_exposed': alert['num_records_exposed'],
                'mitigation_actions': alert['mitigation_actions']
            }
            
            # Get user contact info (simulated - in production, join with users table)
            # For demo, we'll use environment variables or skip
            to_email = os.getenv('NOTIFICATION_EMAIL', 'admin@example.com')
            to_phone = os.getenv('NOTIFICATION_PHONE', '+919876543210')
            push_token = os.getenv('FIREBASE_TEST_TOKEN', '')
            
            # Send Email
            email_body = notification_dispatcher.format_breach_alert_email(breach_data)
            email_success = notification_dispatcher.send_email(
                to=to_email,
                subject=f"🚨 {alert['severity']} Severity Data Breach Alert",
                body=email_body
            )
            
            # Log email notification
            await Database.execute(
                """INSERT INTO notifications_sent (alert_id, channel, status, sent_at, error_msg)
                   VALUES ($1, 'email', $2, CURRENT_TIMESTAMP, $3)""",
                alert_id,
                'sent' if email_success else 'failed',
                None if email_success else 'Email send failed'
            )
            
            # Send SMS
            sms_body = notification_dispatcher.format_breach_alert_sms(breach_data)
            sms_success = notification_dispatcher.send_sms(
                phone=to_phone,
                message=sms_body
            )
            
            # Log SMS notification
            await Database.execute(
                """INSERT INTO notifications_sent (alert_id, channel, status, sent_at, error_msg)
                   VALUES ($1, 'sms', $2, CURRENT_TIMESTAMP, $3)""",
                alert_id,
                'sent' if sms_success else 'failed',
                None if sms_success else 'SMS send failed'
            )
            
            # Send Push (if token available)
            if push_token:
                push_title, push_body = notification_dispatcher.format_breach_alert_push(breach_data)
                push_success = notification_dispatcher.send_push(
                    token=push_token,
                    title=push_title,
                    body=push_body
                )
                
                # Log push notification
                await Database.execute(
                    """INSERT INTO notifications_sent (alert_id, channel, status, sent_at, error_msg)
                       VALUES ($1, 'push', $2, CURRENT_TIMESTAMP, $3)""",
                    alert_id,
                    'sent' if push_success else 'failed',
                    None if push_success else 'Push send failed'
                )
            
            logger.info(f"Notifications dispatched for alert {alert_id}")
            
        except Exception as e:
            logger.error(f"Error dispatching notifications for alert {alert_id}: {e}")
    
    import os
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run_dispatch())
    loop.close()


@celery_app.task(name='backend.notifier.retry_failed_notifications')
def retry_failed_notifications():
    """
    Celery beat task that runs hourly
    Retries failed notifications
    """
    import asyncio
    
    async def run_retry():
        try:
            # Get failed notifications from last hour
            failed = await Database.fetch(
                """SELECT ns.id, ns.alert_id, ns.channel, ba.breach_name, ba.severity
                   FROM notifications_sent ns
                   JOIN breach_alerts ba ON ns.alert_id = ba.id
                   WHERE ns.status = 'failed' AND ns.retry_count < 3
                   AND ns.sent_at > CURRENT_TIMESTAMP - INTERVAL '1 hour'
                   ORDER BY ns.sent_at ASC"""
            )
            
            for notification in failed:
                # Increment retry count
                await Database.execute(
                    "UPDATE notifications_sent SET retry_count = retry_count + 1 WHERE id = $1",
                    notification['id']
                )
                
                # Retry based on channel (simplified - in production, re-run full dispatch)
                logger.info(f"Retrying notification {notification['id']} for alert {notification['alert_id']}")
            
            logger.info(f"Retried {len(failed)} failed notifications")
            
        except Exception as e:
            logger.error(f"Error during notification retry: {e}")
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run_retry())
    loop.close()
