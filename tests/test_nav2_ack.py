from copy import deepcopy
import pytest
from scripts.nav2_ack import configure_ack_timeout


def config():
    return {'bt_navigator': {'ros__parameters': {'default_server_timeout': 1000, 'default_cancel_timeout': 20}},
            'local_costmap': {'local_costmap': {'ros__parameters': {'semantic_grid_layer': {'timeout': .5}}}},
            'controller_server': {'ros__parameters': {'costmap_update_timeout': 1.}}}


def test_default_is_unchanged():
    c = config()
    before = deepcopy(c)
    configure_ack_timeout(c, None, False)
    assert c == before


def test_opt_in_changes_only_acknowledgement():
    c = config()
    expected = deepcopy(c)
    expected['bt_navigator']['ros__parameters']['default_server_timeout'] = 2000
    configure_ack_timeout(c, 2000, True)
    assert c == expected


def test_requires_simulation():
    with pytest.raises(ValueError, match='simulation'):
        configure_ack_timeout(config(), 2000, False)


@pytest.mark.parametrize('bad', [0, -1, 3001, 1.5, True])
def test_invalid_timeout(bad):
    with pytest.raises(ValueError, match='timeout'):
        configure_ack_timeout(config(), bad, True)
