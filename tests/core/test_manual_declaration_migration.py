import runpy

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect, text


def test_manual_declaration_migration_preserves_existing_rows_and_protects_history():
    engine=create_engine('sqlite://')
    migration=runpy.run_path('alembic/versions/0061_manual_declarations.py')
    with engine.begin() as connection:
        connection.execute(text('CREATE TABLE crm_self_declarations (id INTEGER PRIMARY KEY, record_label TEXT)'))
        connection.execute(text("INSERT INTO crm_self_declarations VALUES (1, 'Existing source')"))
        migration['upgrade'].__globals__['op']=Operations(MigrationContext.configure(connection))
        migration['upgrade']()
        assert connection.execute(text('SELECT record_label, local_data, version FROM crm_self_declarations')).one()==('Existing source',None,1)
        migration['downgrade'].__globals__['op']=Operations(MigrationContext.configure(connection))
        connection.execute(text("UPDATE crm_self_declarations SET local_data='{}'"))
        with pytest.raises(RuntimeError,match='Retain manual declarations'):
            migration['downgrade']()


def test_targeted_production_branch_and_development_migration_are_compatible():
    engine=create_engine('sqlite://')
    production=runpy.run_path('alembic/versions/0058_manual_declarations.py')
    development=runpy.run_path('alembic/versions/0061_manual_declarations.py')
    with engine.begin() as connection:
        connection.execute(text('CREATE TABLE crm_self_declarations (id INTEGER PRIMARY KEY, record_label TEXT)'))
        op=Operations(MigrationContext.configure(connection))
        for migration in [production,development,production]:
            migration['upgrade'].__globals__['op']=op
            migration['upgrade']()
        connection.execute(text("INSERT INTO crm_self_declarations (id,record_label,local_data) VALUES (1,'Retained','{}')"))
        development['upgrade']()
        assert connection.execute(text('SELECT local_data,version FROM crm_self_declarations')).one()==('{}',1)
