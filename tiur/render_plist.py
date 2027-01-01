"""Generate the local LaunchAgent definition without registering it."""
import pathlib
import plistlib
import sys

here = pathlib.Path(__file__).resolve().parent
output = here / 'local.tiur.backup.plist'
config = plistlib.loads((here / (output.name + '.template')).read_bytes())
config['ProgramArguments'] = [sys.executable, str(here / 'transfer.py'), 'backup']
data = plistlib.dumps(config)
if output.exists():
    if output.read_bytes() != data:
        sys.exit('Existing plist differs. Review and move it aside before regenerating.')
else:
    with output.open('xb') as stream:
        stream.write(data)
print(output)
