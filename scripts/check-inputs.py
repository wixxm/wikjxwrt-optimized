"""Read-only check for selected 25.12 inputs. Never dispatch a build."""
import hashlib
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SOURCES = {
    'source': ('wixxm/OpenWrt-25.12', 'HEAD'),
    'plugins': ('wixxm/wikjxwrt-feeds', 'HEAD'),
    'config': ('wixxm/wikjxwrtr-config', 'HEAD'),
    'golang': ('wixxm/WikjxWrt-golang', 'HEAD'),
    'passwall': ('Openwrt-Passwall/openwrt-passwall', 'refs/heads/main'),
    'passwall_packages': ('Openwrt-Passwall/openwrt-passwall-packages', 'refs/heads/main'),
    'coremark': ('wixxm/wikjxwrt-coremark', 'HEAD'),
    'sysinfo': ('wixxm/WikjxWrt-ssh', 'HEAD'),
    'geodata': ('sbwml/v2ray-geodata', 'HEAD'),
}


def resolve(target):
    repo, ref = target
    url = 'https://github.com/' + repo + '.git'
    sha = subprocess.check_output(['git', 'ls-remote', '--exit-code', url, ref],
                                  text=True, timeout=60).split()[0]
    if not re.fullmatch('[a-f0-9]{40}', sha):
        raise ValueError(repo)
    return sha


def fingerprint(inputs):
    return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()


def self_test():
    baseline = dict.fromkeys([*SOURCES, 'wikjxwrt.sh'], 'a' * 40)
    expected = fingerprint(baseline)
    assert fingerprint(dict(reversed(list(baseline.items())))) == expected
    for key in baseline:
        assert fingerprint({**baseline, key: 'b' * 40}) != expected, key
    print('PASS: unchanged inputs and independent changes to', len(baseline), 'inputs')


if __name__ == '__main__':
    self_test()
    if sys.argv[1:] != ['--self-test']:
        with ThreadPoolExecutor(max_workers=4) as pool:
            inputs = dict(zip(SOURCES, pool.map(resolve, SOURCES.values())))
        inputs['wikjxwrt.sh'] = hashlib.sha256(Path('wikjxwrt.sh').read_bytes()).hexdigest()
        print(json.dumps(inputs, indent=2))
        print('Observed input fingerprint:', fingerprint(inputs))
