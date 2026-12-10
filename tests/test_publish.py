import json

import pytest

from berkeley_traffic import publish


@pytest.fixture
def fake_repo(tmp_path, monkeypatch):
    """A minimal repository layout with executed notebooks and site sources."""
    for name in publish.SITE_SOURCES:
        (tmp_path / name).write_text(f'# {name}\n')
    executed = tmp_path / 'build/executed'
    executed.mkdir(parents=True)
    for name in ['01_a.ipynb', '02_b.ipynb', publish.MAIN_REPORT]:
        (executed / name).write_text(json.dumps({'cells': [], 'metadata': {},
                                                 'nbformat': 4, 'nbformat_minor': 5}))
    figures = tmp_path / 'outputs/figures'
    figures.mkdir(parents=True)
    (figures / 'plot.png').write_bytes(b'png')
    (figures / '.gitkeep').write_text('')
    monkeypatch.setattr(publish, 'REPO_ROOT', tmp_path)
    return tmp_path


def test_stage_site_copies_executed_notebooks_sources_and_figures(fake_repo):
    stage = publish.stage_site(execute=False)
    assert stage == fake_repo / 'build/site'
    assert sorted(p.name for p in (stage / 'notebooks').iterdir()) == [
        '01_a.ipynb', '02_b.ipynb', publish.MAIN_REPORT]
    for name in publish.SITE_SOURCES:
        assert (stage / name).read_text() == f'# {name}\n'
    assert (stage / 'outputs/figures/plot.png').exists()
    assert not (stage / 'outputs/figures/.gitkeep').exists()


def test_stage_site_replaces_a_previous_stage(fake_repo):
    stale = fake_repo / 'build/site/notebooks/99_old.ipynb'
    stale.parent.mkdir(parents=True)
    stale.write_text('{}')
    publish.stage_site(execute=False)
    assert not stale.exists()


def test_stage_site_requires_executed_notebooks(fake_repo):
    for path in (fake_repo / 'build/executed').iterdir():
        path.unlink()
    with pytest.raises(FileNotFoundError):
        publish.stage_site(execute=False)
