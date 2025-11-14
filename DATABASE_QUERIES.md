# Database Query Reference

## Connect to the Database

```bash
psql -d counter_db
```

## Useful Queries

### View all users
```sql
SELECT id, email, created_at, updated_at FROM users ORDER BY created_at DESC;
```

### Count total users
```sql
SELECT COUNT(*) as total_users FROM users;
```

### View users with password hashes
```sql
SELECT email, password_hash FROM users;
```

### View the counter value
```sql
SELECT * FROM counter;
```

### View users who registered today
```sql
SELECT email, created_at FROM users 
WHERE DATE(created_at) = CURRENT_DATE 
ORDER BY created_at DESC;
```

### Delete a user (by email)
```sql
DELETE FROM users WHERE email = 'test@example.com';
```

### Reset the counter
```sql
UPDATE counter SET value = 0 WHERE id = 1;
```

### View all tables in the database
```sql
\dt
```

### Describe a table structure
```sql
\d users
\d counter
```

## Quick Commands from Terminal

```bash
# View all users
psql -d counter_db -c "SELECT email, created_at FROM users;"

# View counter value
psql -d counter_db -c "SELECT * FROM counter;"

# Count users
psql -d counter_db -c "SELECT COUNT(*) FROM users;"

# Delete test users
psql -d counter_db -c "DELETE FROM users WHERE email LIKE '%test%';"
```

## Security Note

Passwords are stored as bcrypt hashes (e.g., `$2b$12$...`):
- Cannot be reversed to plain text
- Each password has a unique salt
- Secure even if the database is compromised

