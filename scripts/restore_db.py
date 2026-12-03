#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Restore PostgreSQL from a plain SQL dump (pg_dump -F p).

Requires: psql on PATH, DATABASE_URL / Django settings.

  python scripts/restore_db.py backups/laptop_transfer_.../vuvoz_db.sql

Drops and recreates public schema objects via the dump contents.
Target DB must already exist and be reachable.
"""
import os
import subprocess
import sys


def main():
    if len(sys.argv) < 2:
        print('Usage: python scripts/restore_db.py path/to/vuvoz_db.sql')
        sys.exit(1)

    dump_path = os.path.abspath(sys.argv[1])
    if not os.path.isfile(dump_path):
        print(f'File not found: {dump_path}')
        sys.exit(1)

    _script_dir = os.path.dirname(os.path.abspath(__file__))
    _project_root = os.path.dirname(_script_dir)
    if _project_root not in sys.path:
        sys.path.insert(0, _project_root)
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vuvoz.settings')
    import django
    django.setup()
    from django.conf import settings

    db = settings.DATABASES['default']
    if 'postgresql' not in db['ENGINE']:
        print('Only PostgreSQL restore is supported by this script.')
        sys.exit(1)

    name = db.get('NAME', '')
    user = db.get('USER', '')
    password = db.get('PASSWORD', '')
    host = db.get('HOST', 'localhost') or 'localhost'
    port = db.get('PORT', '5432') or '5432'

    env = os.environ.copy()
    if password:
        env['PGPASSWORD'] = str(password)

    # Clean existing objects so restore is repeatable
    clean_sql = (
        'DROP SCHEMA IF EXISTS public CASCADE; '
        'CREATE SCHEMA public; '
        f'GRANT ALL ON SCHEMA public TO {user}; '
        'GRANT ALL ON SCHEMA public TO public;'
    )
    subprocess.run(
        ['psql', '-h', host, '-p', str(port), '-U', user, '-d', name, '-v', 'ON_ERROR_STOP=1', '-c', clean_sql],
        check=True,
        env=env,
    )
    subprocess.run(
        ['psql', '-h', host, '-p', str(port), '-U', user, '-d', name, '-v', 'ON_ERROR_STOP=1', '-f', dump_path],
        check=True,
        env=env,
    )
    print(f'Restored: {dump_path} -> {name}@{host}')


if __name__ == '__main__':
    try:
        main()
    except FileNotFoundError:
        print('psql not found. Install PostgreSQL client and add bin/ to PATH.')
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(f'Restore failed: {e}')
        sys.exit(1)
