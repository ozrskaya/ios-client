#!/usr/bin/env python3
"""Generate a local config for the upstream Telegram iOS build scripts.

Credentials are read from the environment; never print or commit the resulting file.
The simulator-only placeholder does not authorize access to Telegram.
"""
import argparse
import json
import os
import re
from pathlib import Path


def configuration(env, simulator_only=False):
    bundle = env.get('CLIENT_BUNDLE_ID', 'org.morrowlab.ios.dev')
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9-]*(?:\.[A-Za-z0-9-]+)+', bundle):
        raise ValueError('CLIENT_BUNDLE_ID must be a reverse-domain identifier')
    if bundle.lower() in {'ph.telegra.telegraph', 'org.telegram.telegram-ios'} or bundle.lower().startswith(('ph.telegra.', 'org.telegram.')):
        raise ValueError('Use a separate, non-Telegram bundle identifier')
    api_id = env.get('TG_API_ID', '')
    api_hash = env.get('TG_API_HASH', '')
    team = env.get('APPLE_TEAM_ID', '')
    if simulator_only and not api_id and not api_hash:
        api_id, api_hash = '0', '0' * 32
    elif not re.fullmatch(r'[1-9]\d{0,9}', api_id) or api_id == '8' or not re.fullmatch(r'[0-9a-fA-F]{32}', api_hash):
        raise ValueError('Supply your own TG_API_ID and TG_API_HASH; do not use the official client credentials')
    if not team and simulator_only:
        team = '0000000000'
    if not re.fullmatch(r'[A-Z0-9]{10}', team) or (not simulator_only and team == '0000000000'):
        raise ValueError('Supply the Apple Team ID for device builds')
    return {
        'bundle_id': bundle, 'api_id': api_id, 'api_hash': api_hash, 'team_id': team,
        'is_internal_build': 'true', 'is_appstore_build': 'false', 'appstore_id': '0',
        'app_specific_url_scheme': env.get('CLIENT_URL_SCHEME', 'morrow-dev'),
        'premium_iap_product_id': '', 'enable_siri': False, 'enable_icloud': False,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--simulator-only', action='store_true')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        config = configuration(os.environ, args.simulator_only)
    except ValueError as exc:
        parser.error(str(exc))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as handle:
        json.dump(config, handle, indent=2)
        handle.write('\n')
    os.chmod(args.output, 0o600)
    print('Local configuration created (credentials not displayed).')


if __name__ == '__main__':
    main()
