"""Opt-in bounded action acknowledgement experiment for simulation only."""


def configure_ack_timeout(config, timeout_ms, simulation_initial_pose):
    if timeout_ms is None:
        return
    if not simulation_initial_pose:
        raise ValueError('Action acknowledgement experiment requires simulation initial pose')
    if isinstance(timeout_ms, bool) or not isinstance(timeout_ms, int) or not 1 <= timeout_ms <= 3000:
        raise ValueError('Action acknowledgement timeout must be 1..3000 ms')
    params = config['bt_navigator']['ros__parameters']
    params['default_server_timeout'] = timeout_ms
