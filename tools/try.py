"""Start kios in qemu, type forms into its shell, print what it said, stop it. To see a new thing work once, by hand.
  python3 tools/try.py [--x86] [--keep] FILE     FILE: a line SECONDS|FORM for each form (how long to wait after it); $CMD is a command of this machine
RISC-V: out/kernel (sh build.sh), web http://127.0.0.1:18088, https 18443. --x86: out/x86/kios.efi (sh x86/build.sh) with UEFI, the same ports.
The disk is out/tmp/try.img (try86.img), made anew unless --keep. TAIL=N: only the last N characters. SMP=N: N processors (4). A run ends with its last form: keep it under two minutes."""
import os, shutil, subprocess, sys, time
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); os.makedirs('out/tmp', exist_ok=True)
x86, keep = '--x86' in sys.argv, '--keep' in sys.argv
forms = [l for l in open([a for a in sys.argv[1:] if not a.startswith('--')][0]).read().split('\n') if l.strip()]
out = open('out/tmp/try.out', 'wb'); env = dict(os.environ)
if x86:
    os.makedirs('out/tmp/esp/EFI/BOOT', exist_ok=True); shutil.copy('out/x86/kios.efi', 'out/tmp/esp/EFI/BOOT/BOOTX64.EFI')
    fw = '/usr/share/edk2-ovmf/x64/OVMF_'
    if not os.path.exists('out/tmp/vars.fd'): shutil.copy(fw + 'VARS.4m.fd', 'out/tmp/vars.fd')
    cmd = ['qemu-system-x86_64', '-machine', 'q35', '-accel', 'kvm', '-accel', 'tcg', '-cpu', 'max', '-smp', os.environ.get('SMP', '4'), '-m', '4G', '-nographic', '-no-reboot',
           '-drive', 'if=pflash,format=raw,readonly=on,file=' + fw + 'CODE.4m.fd', '-drive', 'if=pflash,format=raw,file=out/tmp/vars.fd',
           '-drive', 'file=fat:rw:out/tmp/esp,format=raw', '-netdev', 'user,id=n,hostfwd=tcp:127.0.0.1:18088-:80,hostfwd=tcp:127.0.0.1:18443-:443', '-device', 'igb,netdev=n',
           '-drive', 'if=none,id=k,format=raw,file=out/tmp/try86.img', '-device', 'ide-hd,drive=k,bus=ide.3']
    if not keep:
        with open('out/tmp/try86.img', 'wb') as f: f.write(b'kidisk0'); f.truncate(1 << 30)
else:
    if not keep: open('out/tmp/try.img', 'wb').truncate(64 << 20)
    env.update(KIOS_HARTS=os.environ.get('SMP', '4'), KIOS_DISK='out/tmp/try.img', KIOS_WEB='18088', KIOS_HTTPS='18443'); cmd = ['sh', 'run.sh']
q = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=out, stderr=subprocess.STDOUT, env=env)
try:
    for i in range(400):      # until it asks for a form
        if b'ki> ' in open('out/tmp/try.out', 'rb').read(): break
        time.sleep(0.1)
    time.sleep(0.5)
    for l in forms:
        n, f = l.split('|', 1)
        if f.startswith('$'): print(subprocess.run(f[1:], shell=True, stdout=-1, stderr=-2, text=True, timeout=60).stdout)
        else: q.stdin.write(f.encode() + (b'\r' if x86 else b'\n')); q.stdin.flush(); time.sleep(float(n))
finally:
    if q.poll() is None: q.kill(); q.wait()
print(open('out/tmp/try.out', errors='replace').read()[-int(os.environ.get('TAIL', '1000000')):])
