"""
Demo version of scanner.py using SQLite (no PostgreSQL/Redis required)
Simplified for local demonstration without Docker
"""
import csv
import hashlib
import httpx
import json
import logging
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile, File, Form
from pydantic import BaseModel

from db_sqlite import DatabaseSQLite, json_to_list, list_to_json
from severity_model import severity_model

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


def normalize_identifier(identifier: str) -> str:
    return identifier.strip()


async def parse_dataset_file(file: UploadFile, default_type: str = 'email') -> Tuple[List[Dict[str, str]], List[str]]:
    """Parse uploaded dataset file and return identifiers with types and any parse errors."""
    content = await file.read()
    text = content.decode('utf-8', errors='replace').strip()
    parsed_items = []
    errors = []

    if not text:
        errors.append('Uploaded file is empty')
        return parsed_items, errors

    # JSON array of strings or objects
    if file.filename.lower().endswith('.json') or text.startswith('['):
        try:
            payload = json.loads(text)
            if isinstance(payload, list):
                for item in payload:
                    if isinstance(item, dict):
                        identifier = normalize_identifier(str(item.get('identifier', '') or ''))
                        identifier_type = str(item.get('type', '') or default_type).lower()
                        if identifier:
                            parsed_items.append({'identifier': identifier, 'type': identifier_type})
                    elif isinstance(item, str):
                        identifier = normalize_identifier(item)
                        if identifier:
                            parsed_items.append({'identifier': identifier, 'type': default_type})
            else:
                errors.append('JSON must be an array of strings or objects')
        except json.JSONDecodeError as e:
            errors.append(f'JSON parse error: {e}')
        return parsed_items, errors

    # CSV file with optional headers
    if file.filename.lower().endswith('.csv') or ',' in text.splitlines()[0]:
        reader = csv.DictReader(text.splitlines())
        if reader.fieldnames:
            has_identifier = 'identifier' in [h.strip().lower() for h in reader.fieldnames]
            has_type = 'type' in [h.strip().lower() for h in reader.fieldnames]
            if has_identifier:
                for row in reader:
                    raw_identifier = row.get('identifier') or row.get('Identifier') or row.get('IDENTIFIER')
                    raw_type = row.get('type') or row.get('Type') or row.get('TYPE')
                    identifier = normalize_identifier(str(raw_identifier or ''))
                    identifier_type = normalize_identifier(str(raw_type or default_type)).lower()
                    if identifier:
                        parsed_items.append({'identifier': identifier, 'type': identifier_type})
                return parsed_items, errors

        # Fallback: simple line-by-line CSV/TSV/one-column file
        for line in text.splitlines():
            entry = normalize_identifier(line.split(',')[0])
            if entry:
                parsed_items.append({'identifier': entry, 'type': default_type})
        return parsed_items, errors

    # Plain text lines
    for line in text.splitlines():
        identifier = normalize_identifier(line)
        if identifier:
            parsed_items.append({'identifier': identifier, 'type': default_type})

    return parsed_items, errors


async def check_hibp_breach(identifier: str, identifier_type: str) -> Optional[Dict]:
    """
    Check if an identifier appears in HIBP breach database (simulated for demo)
    """
    # Simulated breach detection for demo purposes
    if identifier_type == 'email':
        if random.random() < 0.3:  # 30% chance of simulated breach
            return {
                'breach_name': 'Simulated Email Breach',
                'data_classes': ['Email', 'Passwords'],
                'source_type': 'public',
                'num_records_exposed': random.randint(1000, 100000)
            }
    elif identifier_type == 'phone':
        if random.random() < 0.2:  # 20% chance
            return {
                'breach_name': 'Telecom Data Leak',
                'data_classes': ['Phone', 'Address'],
                'source_type': 'forum',
                'num_records_exposed': random.randint(500, 50000)
            }
    elif identifier_type == 'domain':
        if random.random() < 0.4:  # 40% chance
            return {
                'breach_name': 'Corporate Credential Dump',
                'data_classes': ['Passwords', 'Email', 'Financial'],
                'source_type': 'darkweb',
                'num_records_exposed': random.randint(10000, 500000)
            }
    
    return None


# FastAPI endpoints
@router.post("/register")
async def register_identifier(request: RegisterRequest):
    """Register an identifier for monitoring"""
    if request.type not in ['email', 'phone', 'domain']:
        raise HTTPException(status_code=400, detail="Invalid type. Must be 'email', 'phone', or 'domain'")
    
    identifier_hash = sha256_hash(request.identifier)
    
    try:
        # Check if already registered
        existing = DatabaseSQLite.fetchrow(
            "SELECT id FROM monitored_identifiers WHERE identifier_hash = ? AND identifier_type = ?",
            identifier_hash, request.type
        )
        
        if existing:
            return {"status": "already_registered", "identifier_hash": identifier_hash}
        
        # Insert new monitored identifier
        DatabaseSQLite.execute(
            """INSERT INTO monitored_identifiers (identifier_hash, identifier_type, user_id, created_at)
               VALUES (?, ?, ?, CURRENT_TIMESTAMP)""",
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
    """Get dashboard statistics"""
    try:
        # Total monitored identifiers
        total_monitors = DatabaseSQLite.fetchval("SELECT COUNT(*) FROM monitored_identifiers")
        
        # Total breaches found
        breaches_found = DatabaseSQLite.fetchval("SELECT COUNT(*) FROM breach_alerts")
        
        # Average alert time (simulated)
        avg_alert_time = 45.0  # seconds
        
        # Resolved percentage
        total_alerts = DatabaseSQLite.fetchval("SELECT COUNT(*) FROM breach_alerts")
        resolved_alerts = DatabaseSQLite.fetchval("SELECT COUNT(*) FROM breach_alerts WHERE resolved = 1")
        resolved_pct = (resolved_alerts / total_alerts * 100) if total_alerts > 0 else 0
        
        # Monitored identifiers history (latest 20)
        monitored_identifiers = DatabaseSQLite.fetch(
            """SELECT id, identifier_hash, identifier_type, created_at
               FROM monitored_identifiers
               ORDER BY created_at DESC
               LIMIT 20"""
        )
        monitored_identifiers_list = []
        for monitor in monitored_identifiers:
            masked_hash = monitor['identifier_hash'][:8] + "..." + monitor['identifier_hash'][-8:]
            monitored_identifiers_list.append({
                "id": monitor['id'],
                "identifier": masked_hash,
                "type": monitor['identifier_type'],
                "created_at": monitor['created_at']
            })
        
        # Recent alerts (last 10)
        recent_alerts = DatabaseSQLite.fetch(
            """SELECT id, identifier_hash, breach_name, data_classes, severity, detected_at, resolved, source_type, num_records_exposed
               FROM breach_alerts
               ORDER BY detected_at DESC
               LIMIT 10"""
        )
        
        recent_alerts_list = []
        for alert in recent_alerts:
            masked_hash = alert['identifier_hash'][:8] + "..." + alert['identifier_hash'][-8:]
            data_classes = json_to_list(alert['data_classes'])
            recent_alerts_list.append({
                "id": alert['id'],
                "identifier": masked_hash,
                "breach_name": alert['breach_name'],
                "data_classes": data_classes,
                "severity": alert['severity'],
                "detected_at": alert['detected_at'],
                "resolved": bool(alert['resolved']),
                "source_type": alert['source_type'],
                "num_records_exposed": alert['num_records_exposed']
            })
        
        # Daily breach counts for last 7 days
        daily_counts = []
        for i in range(7):
            date = datetime.now() - timedelta(days=i)
            date_str = date.strftime("%Y-%m-%d")
            count = DatabaseSQLite.fetchval(
                """SELECT COUNT(*) FROM breach_alerts 
                   WHERE DATE(detected_at) = ?""",
                date_str
            )
            daily_counts.append({
                "date": date_str,
                "count": count or 0
            })
        
        daily_counts.reverse()  # Oldest to newest
        
        return {
            "total_monitors": total_monitors or 0,
            "breaches_found": breaches_found or 0,
            "avg_alert_time_seconds": avg_alert_time,
            "resolved_pct": round(resolved_pct, 1),
            "monitored_identifiers": monitored_identifiers_list,
            "recent_alerts": recent_alerts_list,
            "daily_counts": daily_counts
        }
        
    except Exception as e:
        logger.error(f"Error fetching dashboard data: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch dashboard data: {str(e)}")


@router.post("/check-breach")
async def check_breach(request: CheckBreachRequest, background_tasks: BackgroundTasks):
    """Trigger immediate breach check for an identifier hash"""
    try:
        # Get identifier details
        identifier_record = DatabaseSQLite.fetchrow(
            "SELECT identifier_type FROM monitored_identifiers WHERE identifier_hash = ?",
            request.identifier_hash
        )
        
        if not identifier_record:
            return {"status": "not_found"}
        
        identifier_type = identifier_record['identifier_type']
        breach_data = await check_hibp_breach(request.identifier_hash, identifier_type)
        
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
            
            alert_id = DatabaseSQLite.fetchval(
                """INSERT INTO breach_alerts 
                   (identifier_hash, breach_name, data_classes, severity, detected_at, resolved,
                    source_type, num_records_exposed, mitigation_actions)
                   VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, 0, ?, ?, ?)
                   RETURNING id""",
                request.identifier_hash,
                breach_data['breach_name'],
                list_to_json(breach_data['data_classes']),
                severity_label,
                breach_data['source_type'],
                breach_data['num_records_exposed'],
                list_to_json(mitigation_actions)
            )
            
            return {"status": "breach_found", "alert_id": alert_id, "severity": severity_label}
        
        return {"status": "no_breach"}
        
    except Exception as e:
        logger.error(f"Error in check_breach: {e}")
        return {"status": "error", "message": str(e)}


@router.post("/resolve-alert")
async def resolve_alert(request: ResolveAlertRequest):
    """Mark an alert as resolved"""
    try:
        DatabaseSQLite.execute(
            """UPDATE breach_alerts 
               SET resolved = 1, resolved_at = CURRENT_TIMESTAMP 
               WHERE id = ?""",
            request.alert_id
        )
        
        return {"status": "resolved", "alert_id": request.alert_id}
        
    except Exception as e:
        logger.error(f"Error resolving alert: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to resolve alert: {str(e)}")


@router.post("/upload-dataset")
async def upload_dataset(file: UploadFile = File(...), default_type: str = Form('email')):
    """Upload an external dataset file and import identifiers for monitoring."""
    try:
        items, parse_errors = await parse_dataset_file(file, default_type)
        registered_count = 0
        already_registered_count = 0
        invalid_count = 0
        scan_results = []

        for item in items:
            identifier = item['identifier']
            identifier_type = item['type']
            if identifier_type not in ['email', 'phone', 'domain']:
                invalid_count += 1
                continue

            identifier_hash = sha256_hash(identifier)
            existing = DatabaseSQLite.fetchrow(
                "SELECT id FROM monitored_identifiers WHERE identifier_hash = ? AND identifier_type = ?",
                identifier_hash, identifier_type
            )

            if existing:
                already_registered_count += 1
                continue

            DatabaseSQLite.execute(
                """INSERT INTO monitored_identifiers (identifier_hash, identifier_type, user_id, created_at)
                   VALUES (?, ?, ?, CURRENT_TIMESTAMP)""",
                identifier_hash, identifier_type, 1
            )
            registered_count += 1

            breach_data = await check_hibp_breach(identifier_hash, identifier_type)
            if breach_data:
                existing_alert = DatabaseSQLite.fetchrow(
                    """SELECT id FROM breach_alerts WHERE identifier_hash = ? AND breach_name = ?
                       AND datetime(detected_at) > datetime('now', '-1 hour')""",
                    identifier_hash, breach_data['breach_name']
                )
                if not existing_alert:
                    score, severity_label = severity_model.predict(
                        data_classes=breach_data['data_classes'],
                        num_records_exposed=breach_data['num_records_exposed'],
                        source_type={'public': 0, 'forum': 1, 'darkweb': 2}.get(breach_data['source_type'], 0),
                        days_since_breach=0
                    )
                    mitigation_actions = severity_model.get_mitigation_actions(
                        severity_label, breach_data['data_classes']
                    )
                    alert_id = DatabaseSQLite.fetchval(
                        """INSERT INTO breach_alerts 
                           (identifier_hash, breach_name, data_classes, severity, detected_at, resolved,
                            source_type, num_records_exposed, mitigation_actions)
                           VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, 0, ?, ?, ?) RETURNING id""",
                        identifier_hash,
                        breach_data['breach_name'],
                        list_to_json(breach_data['data_classes']),
                        severity_label,
                        breach_data['source_type'],
                        breach_data['num_records_exposed'],
                        list_to_json(mitigation_actions)
                    )
                    scan_results.append({
                        'identifier': identifier,
                        'breach_name': breach_data['breach_name'],
                        'severity': severity_label,
                        'alert_id': alert_id,
                    })

        return {
            'processed': len(items),
            'registered': registered_count,
            'already_registered': already_registered_count,
            'invalid': invalid_count,
            'scan_results': scan_results,
            'errors': parse_errors,
            'message': f"Imported {registered_count} identifiers, {already_registered_count} already registered, {invalid_count} invalid entries."
        }
    except Exception as e:
        logger.error(f"Error uploading dataset: {e}")
        raise HTTPException(status_code=500, detail=f"Dataset upload failed: {str(e)}")


@router.post("/scan-all")
async def scan_all_identifiers():
    """Manual trigger to scan all identifiers"""
    try:
        identifiers = DatabaseSQLite.fetch(
            "SELECT id, identifier_hash, identifier_type FROM monitored_identifiers"
        )
        
        results = []
        for identifier_record in identifiers:
            identifier_hash = identifier_record['identifier_hash']
            identifier_type = identifier_record['identifier_type']
            
            breach_data = await check_hibp_breach(identifier_hash, identifier_type)
            
            if breach_data:
                # Check if recently detected
                existing = DatabaseSQLite.fetchrow(
                    """SELECT id FROM breach_alerts 
                       WHERE identifier_hash = ? AND breach_name = ? 
                       AND datetime(detected_at) > datetime('now', '-1 hour')""",
                    identifier_hash, breach_data['breach_name']
                )
                
                if not existing:
                    score, severity_label = severity_model.predict(
                        data_classes=breach_data['data_classes'],
                        num_records_exposed=breach_data['num_records_exposed'],
                        source_type={'public': 0, 'forum': 1, 'darkweb': 2}.get(breach_data['source_type'], 0),
                        days_since_breach=0
                    )
                    
                    mitigation_actions = severity_model.get_mitigation_actions(
                        severity_label, breach_data['data_classes']
                    )
                    
                    alert_id = DatabaseSQLite.fetchval(
                        """INSERT INTO breach_alerts 
                           (identifier_hash, breach_name, data_classes, severity, detected_at, resolved,
                            source_type, num_records_exposed, mitigation_actions)
                           VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, 0, ?, ?, ?)
                           RETURNING id""",
                        identifier_hash,
                        breach_data['breach_name'],
                        list_to_json(breach_data['data_classes']),
                        severity_label,
                        breach_data['source_type'],
                        breach_data['num_records_exposed'],
                        list_to_json(mitigation_actions)
                    )
                    
                    results.append({
                        "identifier_hash": identifier_hash[:8] + "...",
                        "breach": breach_data['breach_name'],
                        "severity": severity_label,
                        "alert_id": alert_id
                    })
        
        return {
            "scanned": len(identifiers),
            "new_breaches": len(results),
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error during scan: {e}")
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")
