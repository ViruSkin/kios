"""An update in qemu as on the server: a disk with the partition the firmware starts from and that of kios, an update over the network, (keep), then what is kept is compared.
  python3 tools/keep.py OLD.efi NEW.efi 10G      two images of x86/pack.sh (VERSION=1000000001 OUT=…, VERSION=2000000002 OUT=…); about 90 s"""
import subprocess,sys,time,os,http.server,threading,runpy
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); old,new,mem=sys.argv[1:4]
D='out/tmp/sys.img'; open(D,'wb').truncate(3<<30)
subprocess.run(['sfdisk','-q',D],input=b'label: gpt\nstart=2048,size=2201600,type=C12A7328-F81F-11D2-BA4B-00A0C93EC93B\nstart=2203648,type=L\n',check=True)
E='out/tmp/esp.img'; open(E,'wb').truncate(2201600*512); subprocess.run(['mkfs.fat','-F32','-s8',E],check=True,stdout=-3)
env=dict(os.environ,MTOOLS_SKIP_CHECK='1')
for c in (['mmd','::/EFI'],['mmd','::/EFI/BOOT'],['mmd','::/EFI/UBUNTU']): subprocess.run([c[0],'-i',E,c[1]],check=True,env=env)
for n in('BOOT/BOOTX64.EFI','UBUNTU/SHIMX64.EFI'): subprocess.run(['mcopy','-i',E,old,'::/EFI/'+n],check=True,env=env)
with open(D,'r+b') as d:
    d.seek(2048*512); d.write(open(E,'rb').read()); d.seek(2203648*512); d.write(b'kidisk0')
srv=subprocess.Popen([sys.executable,'x86/serve.py','127.0.0.1','8071'],env=dict(os.environ,EFI=new),stdout=-3,stderr=-3)
fw='/usr/share/edk2-ovmf/x64/OVMF_'; import shutil; shutil.copy(fw+'VARS.4m.fd','out/tmp/vars2.fd')
out=open('out/tmp/keep.out','wb')
q=subprocess.Popen(['qemu-system-x86_64','-machine','q35','-accel','kvm','-cpu','max','-smp','4','-m',mem,'-nographic','-no-reboot','-drive','if=pflash,format=raw,readonly=on,file='+fw+'CODE.4m.fd','-drive','if=pflash,format=raw,file=out/tmp/vars2.fd',
 '-drive','format=raw,file='+D,'-netdev','user,id=n','-device','igb,netdev=n'],stdin=-1,stdout=out,stderr=out)
try:
    for t,f in ((20,'(update "http://10.0.2.2:8071/kios.up")'),(14,'(keep)'),(35,None)):
        time.sleep(t)
        if f: q.stdin.write(f.encode()+b'\r'); q.stdin.flush()
finally: q.kill(); q.wait(); srv.kill(); srv.wait()
with open(D,'rb') as d: d.seek(2048*512); open(E,'wb').write(d.read(2201600*512))
n=open(new,'rb').read()
for f in('BOOT/BOOTX64.EFI','UBUNTU/SHIMX64.EFI'):
    b=subprocess.run(['mcopy','-i',E,'::/EFI/'+f,'-'],capture_output=True,env=env).stdout
    print(f,len(b),'new' if b==n else 'old' if b==open(old,'rb').read() else 'OTHER: begins at %x of the new'%n.find(b[:4096]))
t=open('out/tmp/keep.out','rb').read().decode(errors='replace'); i=t.find('kios:'); print('\n'.join(l for l in t[i:].split('\n') if any(w in l for w in('version','kept','disk','start','update','memory','rror'))))
