import pytest
from sqlalchemy import select

from app.core.db.models import StagingRow
from app.domain.crm.imports import parse_export, stage_export
from app.domain.models import CRMMah, CRMSelfDeclaration
from app.integration.artifacts.storage import utcnow
from app.portal.crm_routes import router

pytest_plugins = ['tests.portal.test_portal']
PATH = '/crm/self-declarations'
ORIGIN = {'Origin': 'http://testserver'}


def prepare(portal):
    client, factory = portal
    client.app.include_router(router)
    with factory.begin() as session:
        mah = CRMMah(name='Manual Example MAH', created_at=utcnow(), updated_at=utcnow(), contract_status='unknown')
        session.add(mah)
        session.flush()
        identifier = mah.id
    return client, factory, {'mah_id': str(identifier), 'data_year': '2025', 'packs': '1000000', 'sales_group': 'JG-70', 'received_on': '2026-01-15', 'po_number': 'PO-123', 'reference': 'Email from MAH <example>'}


def test_manual_entry_action_calculation_and_edit_invalidation(portal):
    client, factory, data = prepare(portal)
    assert 'New self-declaration' in client.get(PATH).text
    assert client.get(PATH+'/new').status_code == 200
    assert client.post(PATH, data=data).status_code == 403
    response = client.post(PATH, data=data, headers=ORIGIN)
    assert response.status_code == 200
    assert 'No current fee calculation' in response.text
    assert 'Email from MAH &lt;example&gt;' in response.text
    with factory() as session:
        record = session.scalar(select(CRMSelfDeclaration))
        identifier, version = record.id, record.version
        assert record.source_row_id is None and record.local_data['entry']['RX sales group']=='JG-70'
        assert 'calculation' not in record.local_data
    url=f'{PATH}/{identifier}'
    assert client.post(url+'/calculate', data={'version':version}, headers=ORIGIN).status_code==200
    page=client.get(url).text
    assert 'CHF 38600.00' in page and 'Local development operator' in page
    with factory() as session:
        record=session.get(CRMSelfDeclaration,identifier)
        version=record.version
        assert record.local_data['calculation']['invoice_year']==2026
        assert len(record.local_data['history'])==1
    # A new explicit request using unchanged inputs retains one calculation receipt.
    assert client.post(url+'/calculate', data={'version':version}, headers=ORIGIN).status_code==200
    with factory() as session:
        assert len(session.get(CRMSelfDeclaration,identifier).local_data['history'])==1
    assert client.post(url+'/edit', data={**data,'packs':'0','version':version-1}, headers=ORIGIN).status_code==409
    assert client.post(url+'/edit', data={**data,'packs':'0','version':version}, headers=ORIGIN).status_code==200
    assert 'No current fee calculation' in client.get(url).text
    with factory() as session:
        record=session.get(CRMSelfDeclaration,identifier)
        assert record.packs_sold==0 and 'calculation' not in record.local_data
        assert len(record.local_data['history'])==2
        assert record.local_data['history'][0]['total']=='38600.00'


@pytest.mark.parametrize('change', [{'packs':'-1'}, {'packs':'1.5'}, {'sales_group':'BAD'}, {'data_year':'9999'}, {'received_on':'2099-01-01'}, {'received_on':'2026-99-99'}, {'mah_id':'99999'}])
def test_invalid_manual_values_do_not_create_records(portal, change):
    client,factory,data=prepare(portal)
    assert client.post(PATH,data={**data,**change},headers=ORIGIN).status_code==422
    with factory() as session:
        assert session.scalar(select(CRMSelfDeclaration)) is None


def test_duplicate_mah_year_and_imported_values_are_protected(portal):
    client,factory,data=prepare(portal)
    raw=b'Record Id,MAH Name,Declaration year,RX packs sold,RX sales group,Base fee amount,Status\nOriginal,Manual Example MAH,2025,1000000,JG-70,1500,Invoice sent\n'
    with factory.begin() as session:
        dataset, _=stage_export(session,parse_export('Self-declarations',raw),raw,'import.csv')
        row=session.scalar(select(StagingRow).where(StagingRow.staging_dataset_id==dataset.id))
        record=CRMSelfDeclaration(source_key='imported',source_row_id=row.id,mah_id=int(data['mah_id']),record_label='Original',source_mah_name='Manual Example MAH',declaration_year=2025,packs_sold=1000000,status='Invoice sent')
        session.add(record);session.flush();identifier=record.id;original=dict(row.raw_row_json)
    assert client.post(PATH,data=data,headers=ORIGIN).status_code==409
    assert client.get(f'{PATH}/{identifier}/edit').status_code==409
    assert client.post(f'{PATH}/{identifier}/calculate',data={'version':'1'},headers=ORIGIN).status_code==200
    with factory() as session:
        record=session.get(CRMSelfDeclaration,identifier)
        assert record.status=='Invoice sent' and record.local_data['calculation']['total']=='38600.00'
        assert session.get(StagingRow,record.source_row_id).raw_row_json==original


def pending_import(factory, data):
    raw=b'Record Id,MAH Name,Declaration year,RX packs sold,RX sales group,Base fee amount,Status\nPending,Manual Example MAH,2025,,,1500,Selfdeclaration sent\n'
    with factory.begin() as session:
        dataset,_=stage_export(session,parse_export('Self-declarations',raw),raw,'pending.csv')
        row=session.scalar(select(StagingRow).where(StagingRow.staging_dataset_id==dataset.id))
        record=CRMSelfDeclaration(source_key='pending',source_row_id=row.id,mah_id=int(data['mah_id']),record_label='Pending',source_mah_name='Manual Example MAH',declaration_year=2025,packs_sold=None,status='Selfdeclaration sent')
        session.add(record);session.flush()
        return record.id,dict(row.raw_row_json)


def test_pending_import_receives_manual_response_without_replacing_original(portal):
    client,factory,data=prepare(portal)
    identifier,original=pending_import(factory,data)
    url=f'{PATH}/{identifier}'
    assert 'Record manual response' in client.get(url).text
    # A duplicate submission becomes an explicit review form, never an implicit update.
    duplicate=client.post(PATH,data=data,headers=ORIGIN)
    assert duplicate.status_code==409 and 'Save response' in duplicate.text
    assert f'action="{url}/response"' in duplicate.text
    assert 'value="1000000"' in duplicate.text and 'selected>JG-70' in duplicate.text
    with factory() as session:
        assert session.get(CRMSelfDeclaration,identifier).packs_sold is None
    assert client.post(url+'/response',data={**data,'version':'1'},headers=ORIGIN).status_code==200
    page=client.get(url).text
    assert 'Manual response' in page and 'Edit manual response' in page
    assert 'Calculate annual fee' in page and 'No current fee calculation' in page
    with factory() as session:
        record=session.get(CRMSelfDeclaration,identifier);version=record.version
        assert record.packs_sold==1000000 and record.status=='Selfdeclaration received'
        assert record.local_data['origin']=='manual_response'
        assert session.get(StagingRow,record.source_row_id).raw_row_json==original
    assert client.post(url+'/calculate',data={'version':version},headers=ORIGIN).status_code==200
    assert 'CHF 38600.00' in client.get(url).text
    with factory() as session:
        record=session.get(CRMSelfDeclaration,identifier);version=record.version
    assert client.post(url+'/response',data={**data,'packs':'0','version':version},headers=ORIGIN).status_code==200
    with factory() as session:
        record=session.get(CRMSelfDeclaration,identifier)
        assert 'calculation' not in record.local_data
        assert record.local_data['history'][1]['total']=='38600.00'
        assert session.get(StagingRow,record.source_row_id).raw_row_json==original


def test_response_guards_identity_stale_state_and_billing(portal):
    client,factory,data=prepare(portal)
    identifier,_=pending_import(factory,data);url=f'{PATH}/{identifier}/response'
    assert client.post(url,data={**data,'version':1}).status_code==403
    assert client.post(url,data={**data,'version':0},headers=ORIGIN).status_code==409
    assert client.post(url,data={**data,'data_year':'2024','version':1},headers=ORIGIN).status_code==422
    assert client.post(url,data={**data,'mah_id':'99999','version':1},headers=ORIGIN).status_code==422
    with factory.begin() as session:
        record=session.get(CRMSelfDeclaration,identifier)
        row=session.get(StagingRow,record.source_row_id)
        row.raw_row_json={**row.raw_row_json,'Invoice number':'RE-PROTECTED'}
    assert client.get(url).status_code==409
    assert client.post(url,data={**data,'version':1},headers=ORIGIN).status_code==422
    with factory() as session:
        assert session.get(CRMSelfDeclaration,identifier).packs_sold is None
