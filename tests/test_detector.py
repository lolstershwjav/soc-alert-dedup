import pytest
from detector import group_alerts

def a(i, msg='endpoint protection stopped unexpectedly', host='a', severity='high'):
    return dict(id=str(i),message=msg,host=host,severity=severity)

def test_duplicates():
    assert len(group_alerts([a(1),a(2)])) == 1

def test_hosts():
    assert len(group_alerts([a(1),a(2,host='b')])) == 2

def test_severity():
    assert len(group_alerts([a(1),a(2,severity='low')])) == 2

def test_unrelated():
    assert len(group_alerts([a(1),a(2,'usb drive attached')])) == 2

def test_empty():
    assert group_alerts([]) == []

def test_duplicate_id():
    with pytest.raises(ValueError): group_alerts([a(1),a(1)])

def test_threshold():
    with pytest.raises(ValueError): group_alerts([a(1)],0)

def test_order():
    rows=[a(1),a(2),a(3,'usb drive attached')]
    assert group_alerts(rows)==group_alerts(rows[::-1])

def test_preservation():
    rows=[a(1),a(2),a(3,'usb drive attached')]
    assert sorted(x for g in group_alerts(rows) for x in g['members'])==['1','2','3']

def test_invalid():
    with pytest.raises(ValueError): group_alerts([{'id':'1'}])
