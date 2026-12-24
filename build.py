"""Build the Debian binary package from an explicit file list, without host data."""
import io,hashlib,tarfile,lzma
from pathlib import Path
base=Path(__file__).resolve().parent
version="1.0.0"
def archive(files):
    stream=io.BytesIO()
    with tarfile.open(fileobj=stream,mode="w",format=tarfile.GNU_FORMAT) as tar:
        for name,(data,mode) in files.items():
            f=tarfile.TarInfo("./"+name)
            f.size=len(data);f.mode=mode
            tar.addfile(f,io.BytesIO(data))
    return lzma.compress(stream.getvalue())
def ar(name,data):
    head=f"{name+'/':16}{0:<12}{0:<6}{0:<6}{100644:<8}{len(data):<10}`\n".encode()
    return head+data+b'\n'*(len(data)%2)
control=f"""Package: sasos-bridge
Version: {version}
Architecture: amd64
Section: utils
Priority: optional
Maintainer: SasOS Desktop <sasos@localhost>
Depends: python3, python3-gi, gir1.2-gtk-3.0, wine, wine64, konsole, kate
Recommends: wine32:i386
Description: Open trusted Windows applications and batch files with confirmation
 Interactive Wine launcher for SasOS Desktop and Debian 13 KDE.
"""
def read(name):return (base/'src'/name).read_bytes().replace(b'\r\n',b'\n')
files={'usr/bin/sas-bridge':(read('sas-bridge'),0o755),
       'usr/share/applications/sas-bridge.desktop':(read('sas-bridge.desktop'),0o644),
       'usr/share/icons/hicolor/scalable/apps/sas-bridge.svg':(read('sas-bridge.svg'),0o644)}
payload=b'!<arch>\n'+ar('debian-binary',b'2.0\n')+ar('control.tar.xz',archive({'control':(control.encode(),0o644)}))+ar('data.tar.xz',archive(files))
out=base/'docs';out.mkdir(exist_ok=True)
deb=out/'sasos-bridge.deb'
deb.write_bytes(payload)
(out/'SHA256SUMS').write_text(hashlib.sha256(payload).hexdigest()+'  '+deb.name+'\n',encoding='ascii')
print(deb,len(payload))
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
with ZipFile(out/'source.zip','w') as archive:
    for path in [base/'build.py',base/'README.md',base/'src/sas-bridge',base/'src/sas-bridge.desktop',base/'src/sas-bridge.svg']:
        archive.writestr(ZipInfo(path.relative_to(base).as_posix()),path.read_bytes(),compress_type=ZIP_DEFLATED)

