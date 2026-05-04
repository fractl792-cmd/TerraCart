"""Setup database schema"""
import sys
import os

# Add the terraCart_ecommerce package directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'terraCart_ecommerce'))

from database.connection import execute_query

schema_path = os.path.join(os.path.dirname(__file__), 'terraCart_ecommerce', 'database', 'schema.sql')
if os.path.exists(schema_path):
    with open(schema_path, 'r', encoding='utf-8') as f:
        raw = f.read()
    
    # Remove comments and split by semicolon
    lines = []
    for line in raw.split('\n'):
        # Remove SQL comments
        if '--' in line:
            line = line[:line.index('--')]
        line = line.strip()
        if line:
            lines.append(line)
    
    # Join lines and split by semicolon
    full_sql = ' '.join(lines)
    stmts = full_sql.split(';')
    
    count = 0
    errors = 0
    for stmt in stmts:
        stmt = stmt.strip()
        if stmt:
            try:
                execute_query(stmt)
                count += 1
            except Exception as e:
                errors += 1
                if 'already exists' not in str(e).lower():
                    print(f'⚠ {e}')
    
    print(f'✓ Schema setup completed! {count} statements executed.')
    if errors > 0:
        print(f'⚠ {errors} statements had warnings (likely "already exists")')
else:
    print('Schema file not found at', schema_path)


