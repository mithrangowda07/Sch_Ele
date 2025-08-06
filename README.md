# Data Directory

This directory contains the database files and data for the home automation error injection system.

## Files

- `home_automation_enhanced.db` - Main operational database
- `ml_training_data.db` - Dedicated ML training database
- Database backups and exports

## Database Schema

### Main Database Tables

1. **sensor_logs** - Sensor reading events
2. **cloud_logs** - Cloud upload events  
3. **ui_logs** - User interface events
4. **error_events** - Error events with full context
5. **normal_events** - Normal operational events
6. **system_metrics** - System performance metrics

### ML Database Tables

1. **ml_features** - Extracted ML features for training
2. **ml_labels** - Training labels for supervised learning
3. **model_performance** - Model performance tracking

## Data Retention

- Operational data: 30 days default
- ML training data: Permanent (or until manual cleanup)
- System metrics: 7 days default

## Backup Strategy

Regular backups should be implemented for production use:

```bash
# Create backup
sqlite3 home_automation_enhanced.db ".backup backup_$(date +%Y%m%d_%H%M%S).db"

# Restore from backup
sqlite3 new_database.db ".restore backup_file.db"
```

## Data Export

Use the API endpoints to export data:

- `/api/export/ml-data` - Export ML training data
- `/api/events/all` - Export all events
- `/api/stats/errors` - Export error statistics
