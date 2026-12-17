"""MANA: read-only source checks. No installer is executed."""
import hashlib, pathlib, re, subprocess, json
P = pathlib.Path
scripts = ['ZapretManager_LuCI.sh','Zapret-Manager.sh','ZapretManager_Select.sh','files/proxy_zms.sh','files/Mixomo/mixomo_openwrt_install.sh']
for name in scripts:
    data = P(name).read_bytes()
    assert not re.search(rb'StressOzz/(Zapret-Manager|Test)', data, re.I), name
    assert b'shuvarinov-stack/MANA/' in data, name
    subprocess.run(['sh','-n',name],check=True)
    if name == scripts[0]: ui = data.decode()
    print(hashlib.sha256(data).hexdigest(), name)
assert ui.startswith('#!/bin/sh\n') and 'Web UI:' in '\n'.join(ui.splitlines()[-5:])
assert 'ZM_SCRIPT_URL="https://raw.githubusercontent.com/shuvarinov-stack/MANA/' in ui
assert 'MANA для LuCI и Web' in ui and '<title>MANA</title>' in ui
matches = re.findall(r"^([^\n]*<< *'ZM_INSTALLER_EOF')\n(.*?)^ZM_INSTALLER_EOF$",ui,re.M|re.S)
assert len(matches) >= 50 and len(matches)==ui.splitlines().count("ZM_INSTALLER_EOF")
totals = {}
for header,body in matches:
    if '.js\'' in header or '.js"' in header:
        kind = 'JS'
        subprocess.run(['node','--check'],input='(function(){\n'+body+'\n})',text=True,check=True)
    elif '.json' in header:
        kind='JSON'
        json.loads(body)
    elif '.sh' in header or body.startswith('#!/bin/sh'):
        kind='shell'
        subprocess.run(['bash','-n'],input=body,text=True,check=True)
    else: kind='other'
    totals[kind]=totals.get(kind,0)+1
print('Embedded blocks:', len(matches),totals)
print('Static checks passed. No device test performed.')
